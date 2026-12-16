# Page: MobileGym Overview

# MobileGym Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DISCLAIMER.md](DISCLAIMER.md)
- [LICENSE](LICENSE)
- [LICENSE-DATA](LICENSE-DATA)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [README_zh.md](README_zh.md)

</details>



MobileGym is a browser-hosted mobile simulation environment (Android-like) designed for training and benchmarking vision-language GUI Agents [AGENTS.md:7-7](). Built with React, Vite, and TypeScript, it provides a fully programmable state model where the entire environment—including apps, system settings, and hardware status—is represented as a structured JSON snapshot [README.md:27-27](). This architecture enables deterministic evaluation, sub-millisecond judging, and massive parallelism for Reinforcement Learning (RL) workloads [README.md:77-80]().

### Core Capabilities
*   **Fully Programmable State:** Capture, configure, and restore the environment as a JSON blob [README.md:77-77]().
*   **Deterministic Judges:** Programmatic check functions eliminate the need for stochastic VLM-based evaluation [README.md:78-78]().
*   **High Parallelism:** Supports up to 256 parallel instances on a single server with low resource overhead (~400MB RAM per instance) [README.md:80-80]().
*   **Sim-to-Real Fidelity:** Validated transfer of training gains from simulation to real-world devices [README.md:82-82]().

**Sources:** [AGENTS.md:5-10](), [README.md:27-30](), [README.md:75-85]()

---

### Three-Layer Architecture

MobileGym is organized into three distinct layers that bridge the gap between high-level agent goals and low-level browser execution.

#### 1. OS Layer (`os/`)
The foundation of the simulator, mimicking Android system behaviors. It manages the activity stack via `TaskManager.ts`, handles hardware-like back navigation via `BackDispatcher.ts`, and provides core services (Location, Battery, Connectivity) that apps consume [AGENTS.md:60-70]().
*   **Key Entity:** `OSContext.tsx` delegates system logic and exposes the `window.__OS__` and `window.__SIM__` APIs [AGENTS.md:64-64]().

#### 2. Apps Layer (`apps/`, `system/`)
Contains simulated versions of third-party and system applications. Apps are built as modular React components and discovered automatically via Vite's `import.meta.glob` [AGENTS.md:72-74](). They follow a strict declarative navigation contract to allow static analysis and trajectory synthesis [AGENTS.md:77-80]().
*   **Key Entity:** `AppNavigatorRegistry.ts` manages cross-app routing and activity registration [AGENTS.md:68-68]().

#### 3. Benchmark Layer (`bench_env/`)
A Python-based framework that orchestrates tasks, manages agents, and executes judges. It communicates with the simulator via Playwright to inject state, trigger actions, and extract snapshots for evaluation [AGENTS.md:43-45]().
*   **Key Entity:** `BaseTask` and `CriteriaTask` define the lifecycle of a benchmark episode [bench_env/README.md]().

For a deep dive into these interactions, see [Three-Layer Architecture](#1.2).

**Sources:** [AGENTS.md:56-80]()

---

### System Data Flow & Code Entities

The following diagram illustrates how natural language tasks are translated into code-level state manipulations and browser-based execution.

**Task Execution Workflow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["Task Template (e.g., 'Send SMS to Mom')"]
    end

    subgraph "Benchmark Layer (bench_env/)"
        Runner["Runner (run.py)"]
        TaskObj["Task Instance (CriteriaTask)"]
        Agent["Agent Adapter (BaseAgent)"]
    end

    subgraph "OS & App Layer (os/ & apps/)"
        SIM_API["window.__SIM__ API"]
        OS_Store["OsStateStore.ts"]
        App_Store["Zustand App Store (state.ts)"]
    end

    Task --> TaskObj
    TaskObj -- "_prepare()" --> SIM_API
    SIM_API -- "Patch State" --> OS_Store
    SIM_API -- "Patch Data" --> App_Store
    Agent -- "Action (CLICK/TYPE)" --> SIM_API
    Runner -- "evaluate()" --> SIM_API
```
**Sources:** [AGENTS.md:7-7](), [AGENTS.md:64-66](), [README.md:132-143]()

---

### Simulator State Model

MobileGym separates state into "World Data" and "Runtime Overlay" to ensure snapshots remain lightweight and manageable.

| State Type | Description | Code Implementation |
| :--- | :--- | :--- |
| **World Data** | Large, read-only JSON datasets (e.g., product catalogs, chat history). | `apps/*/data/index.ts` [AGENTS.md:73-73]() |
| **Runtime Overlay** | Volatile, user-specific changes (e.g., draft text, toggled settings). | `os/OsStateStore.ts` & App `state.ts` [AGENTS.md:70-70]() |
| **OS Global** | System-wide hardware and preference states. | `window.__SIM__.getState()` [AGENTS.md:65-65]() |

**Bridge: State to Code Entity**
```mermaid
graph LR
    subgraph "Runtime Snapshot"
        Snapshot["__SIM__.getState() Output"]
    end

    subgraph "OS State (os/)"
        Snapshot --> Settings["os.settings (OsStateStore.ts)"]
        Snapshot --> Hardware["os.hardware (OsStateStore.ts)"]
    end

    subgraph "App State (apps/)"
        Snapshot --> AppData["app_states (AppStateRegistry.ts)"]
    end

    subgraph "Judgement (bench_env/)"
        Settings --> Judge["check_goals()"]
        AppData --> Judge
    end
```
**Sources:** [AGENTS.md:65-65](), [AGENTS.md:70-71](), [README.md:56-56]()

---

### Navigation & Wiki Structure

*   **[Getting Started](#1.1)**: Installation, environment setup (Node/Python), and running your first task.
*   **[Three-Layer Architecture](#1.2)**: Detailed breakdown of the `os/`, `apps/`, and `bench_env/` interaction.
*   **OS Layer**: Deep dive into the `TaskManager`, `BackDispatcher`, and system services.
*   **Apps Layer**: Documentation on the App Module Contract and declarative navigation.
*   **Benchmark Layer**: Guide to task authoring, agent adapters, and the judge system.
*   **Infrastructure**: Details on the Vite build pipeline and Nginx gateway.

**Sources:** [README.md:31-46](), [AGENTS.md:56-59]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



MobileGym is a browser-hosted mobile simulation platform designed for training and evaluating GUI agents with fully programmable state. This page provides a technical walkthrough for setting up the environment, configuring external integrations, and executing your first benchmark task.

The system consists of a **Simulator** (a React-based Android-like OS running in a browser) and a **Benchmark Environment** (a Python framework that orchestrates agents and judges via Playwright).

## Prerequisites

Before installation, ensure your environment meets the following requirements:

*   **Node.js**: Version ≥ 22 [README.md:11-11]()
*   **Python**: Version ≥ 3.11 [README.md:12-12]()
*   **Playwright**: Required for the Python benchmark layer to control the browser-based simulator.
*   **MobileGym-Data**: A companion repository containing large static assets (wallpapers, media, app icons).

Sources: [README.md:11-12]()

---

## 1. Installation

### Simulator Setup (Frontend)
The simulator is built with Vite and React. It acts as the "World" that agents interact with.

```bash
# Clone the repository
git clone https://github.com/Purewhiter/mobilegym.git
cd mobilegym

# Install Node dependencies
npm install

# (Optional) Clone the data repository for full asset support
git clone https://github.com/Purewhiter/mobilegym-data.git public/cdn
```

### Benchmark Environment Setup (Python)
The benchmark layer handles agent communication, task sampling, and state-based judging.

```bash
# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate

# Install Python dependencies
pip install -e .

# Install Playwright browser binaries
playwright install chromium
```

Sources: [README.md:39-42](), [CONTRIBUTING.md:19-25]()

---

## 2. Booting the Simulator

You can run the simulator in two modes: **Development** (for UI work and manual testing) or **Preview** (optimized for benchmarks).

| Command | Purpose |
| :--- | :--- |
| `npm run dev` | Starts Vite dev server with Hot Module Replacement (HMR). |
| `npm run build` | Compiles the project into the `dist/` directory. |
| `npm run preview` | Serves the production build locally. |

By default, the simulator is accessible at `http://localhost:5173`. You can interact with it manually to explore the 28 simulated apps.

Sources: [README.md:40-40](), [5.1 Build Pipeline & Vite Tooling (Table of Contents)]()

---

## 3. Configuration & API Keys

MobileGym is functional offline, but certain apps (Map, Weather) and built-in AI services can be enhanced with external APIs. Configuration is managed via a `.env` file.

Copy the template:
```bash
cp .env.example .env
```

### Key Configuration Options
| Variable | Description | Impact |
| :--- | :--- | :--- |
| `VITE_GOOGLE_MAPS_API_KEY` | Key for Google Maps JS API. | Enables live fallback for `apps/Map`. [.env.example:5-16]() |
| `VITE_AMAP_API_KEY` | AMap Web Service key. | Used for reverse geocoding in `apps/Weather`. [.env.example:23-28]() |
| `VITE_AI_BASE_URL` | OpenAI-compatible endpoint. | Powers the built-in OS `AIService`. [.env.example:38-44]() |
| `VITE_CDN_BASE` | Prefix for large static files. | Maps `/cdn` to `mobilegym-data`. [.env.example:49-55]() |

Sources: [.env.example:1-70]()

---

## 4. Running a First Task

To run a task, use the `bench_env.run` module. This script boots the simulator via Playwright, injects the task state, and allows an agent to attempt the objective.

### Running with a Human Agent (Manual Control)
To test if the environment is working correctly without an LLM:
```bash
python -m bench_env.run --task-id "calendar-add-event" --agent human
```

### Running with an LLM Agent
To run a task using an automated agent (e.g., `generic_v2` which uses the `LLMClient`):
```bash
# Ensure your OPENAI_API_KEY is set in your shell environment
export OPENAI_API_KEY="your-key"
python -m bench_env.run --task-id "contacts-delete-entry" --agent generic_v2 --model-name "gpt-4o"
```

### Task Execution Data Flow
The following diagram illustrates how the Python runner interacts with the browser-based OS layer:

**System Communication Flow**
```mermaid
graph TD
    subgraph "Python Process (Benchmark Layer)"
        Runner["bench_env.run"]
        Agent["BaseAgent (e.g., GenericV2Agent)"]
        Judge["CriteriaTask._check_goals()"]
    end

    subgraph "Browser Process (OS Layer)"
        Simulator["window.__SIM__"]
        OS["window.__OS__"]
        Apps["React App Components"]
    end

    Runner -->|"1. Boot & Reset State"| Simulator
    Runner -->|"2. Observe (Screenshot/Tree)"| Agent
    Agent -->|"3. Action (Click/Type)"| Runner
    Runner -->|"4. Playwright evaluate()"| OS
    OS -->|"5. Update State"| Apps
    Apps -->|"6. Trigger Re-render"| Simulator
    Runner -->|"7. Final Snapshot"| Judge
```

Sources: [README.md:42-42](), [4.1 Running Benchmarks (Table of Contents)](), [4.5 Agent Adapters (Table of Contents)]()

---

## 5. Task Catalogue

MobileGym includes 416 task templates. You can list available tasks and suites using the CLI:

*   **List all tasks**: `python -m bench_env.run --list`
*   **List tasks as Markdown**: `python -m bench_env.run --list-md`
*   **Filter by App**: `python -m bench_env.run --suite "clock"`

### Task Hierarchy
Tasks are organized by complexity levels (L1 to L4) and app suites.

| Suite | Description | Example Task ID |
| :--- | :--- | :--- |
| `system` | Core OS functions (Settings, Files). | `settings-change-wallpaper` |
| `commerce` | Shopping and payment (Alipay, eBay). | `ebay-search-item` |
| `content` | Social media and news (Reddit, X). | `reddit-post-comment` |
| `crossapp` | Tasks requiring multiple apps. | `crossapp-commerce-1` |

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "Task Definition Space"
        T["Task ID (e.g., 'sms-send')"]
        M["Metadata (Capability/Difficulty)"]
    end

    subgraph "Code Implementation Space"
        BC["BaseTask [bench_env/scripts/task_listing.py]"]
        ATC["AnswerTask [bench_env/task/base.py]"]
        CTC["CriteriaTask [bench_env/task/base.py]"]
    end

    T --- BC
    BC --- ATC
    BC --- CTC
```

Sources: [README.md:27-27](), [4.6 Task Splits & Catalogue (Table of Contents)]()

---

# Page: Three-Layer Architecture

# Three-Layer Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)

</details>



MobileGym is structured into three distinct layers that simulate a mobile environment, manage application logic, and orchestrate benchmark tasks. This layered approach separates the low-level "hardware" and system services from the high-level task definitions and agent evaluations.

## Architecture Overview

The architecture follows a strict hierarchy where each layer communicates through well-defined APIs and global objects.

| Layer | Directory | Responsibility | Key Entities |
| :--- | :--- | :--- | :--- |
| **Benchmark Layer** | `bench_env/` | Orchestrates episodes, executes agent actions, and judges task completion. | `BaseTask`, `BaseAgent`, `Judge` |
| **Apps Layer** | `apps/`, `system/` | Implements individual application logic and UI. | `manifest.ts`, `*App.tsx`, `state.ts` |
| **OS Layer** | `os/` | Manages tasks, navigation, system services, and hardware state. | `TaskManager`, `SystemShell`, `OSContext` |

### Communication Bridge
The layers communicate via a set of global JavaScript APIs exposed on the `window` object. The Benchmark layer (Python/Playwright) calls these APIs to manipulate the OS and Apps layers (React/TypeScript).
- **`window.__SIM__`**: Simulation control (get state, reset, time control).
- **`window.__OS__`**: OS-level operations (open app, close app, back button).
- **`window.__SIM_INPUT__`**: Synthetic user input (tap, swipe, type).

### Data Flow Diagram
This diagram illustrates how the Python Benchmark environment interacts with the TypeScript OS and App layers.

"MobileGym Communication Flow"
```mermaid
graph TD
    subgraph "Benchmark Layer (Python)"
        A["bench_env/run.py"] -- "calls" --> B["BaseTask.py"]
        B -- "Playwright evaluate()" --> C["window.__SIM__"]
        B -- "Playwright evaluate()" --> D["window.__SIM_INPUT__"]
    end

    subgraph "Browser Runtime (JS/TS)"
        C -- "Accesses" --> E["TaskManager.ts"]
        C -- "Accesses" --> F["AppStateRegistry.ts"]
        D -- "Triggers" --> G["SystemShell.tsx"]
        
        subgraph "OS Layer"
            E
            F
            H["OSContext.tsx"]
        end

        subgraph "Apps Layer"
            I["apps/*/state.ts"]
            J["apps/*/*App.tsx"]
        end
        
        E -- "Mounts/Hides" --> J
        F -- "Syncs with" --> I
    end
```
Sources: [`AGENTS.md:7-70`](), [`os/OSContext.tsx:1-20`]()

---

## 1. OS Layer (`os/`)

The OS layer provides the foundational infrastructure of the simulated Android environment. It is responsible for lifecycle management, system-wide state, and providing mock services that apps must use instead of native browser APIs.

### Key Components
- **`TaskManager.ts`**: Manages the stack of `ActivityInstance` objects within `Task` objects. It handles the "Recents" list and controls which app is currently visible. [ `os/TaskManager.ts:1-50`]()
- **`SystemShell.tsx`**: The root UI component that renders the Status Bar, Navigation Bar, and the container for all backgrounded and foregrounded apps. It implements `adjustResize` logic for the keyboard. [ `os/SystemShell.tsx:1-100`]()
- **`OSContext.tsx`**: A React Context provider that delegates calls to managers and exposes the `window.__SIM__` and `window.__OS__` APIs. [ `os/OSContext.tsx:1-100`]()
- **`BackDispatcher.ts`**: A priority-based registry for the hardware back button. Components like dialogs register with high priority (e.g., 1000) while apps register with low priority (100). [ `os/BackDispatcher.ts:1-40`]()

### OS Services
To ensure determinism and simulation control, apps are forbidden from using native APIs like `Date.now()` or `fetch()`. Instead, they use:
- **`TimeService`**: Controlled via `__SIM_TIME__`.
- **`NetworkService`**: Simulates connectivity states (WiFi, 5G, Airplane mode).
- **`FileSystemService`**: Manages the virtual `/sdcard/`.

Sources: [`AGENTS.md:60-76`]()

---

## 2. Apps Layer (`apps/` & `system/`)

The Apps layer contains the simulated applications. Each app is a self-contained module that follows a strict contract to be auto-discovered by the OS.

### App Structure
Apps are categorized into `system/` (core utilities like Settings, SMS, Contacts) and `apps/` (third-party simulations like WeChat, Map, Spotify).

| File | Role |
| :--- | :--- |
| `manifest.ts` | Metadata (ID, icon, theme, permissions). |
| `*App.tsx` | Entry point, usually containing a `MemoryRouter`. |
| `navigation.declaration.ts` | A Finite State Machine (FSM) defining routes and UI states. |
| `state.ts` | The app's Zustand store for runtime state. |
| `data/index.ts` | The "World Data" — large, static JSON datasets. |

### The Two-Layer Data Model
MobileGym uses a layered state model to handle large datasets efficiently:
1.  **World Data**: Large, read-mostly JSON files (e.g., thousands of contacts or map points). This data is **not** included in state snapshots to keep them lightweight.
2.  **Runtime Overlay**: A Zustand store containing only the modifications (mutations) made during the session.

When the OS or Benchmark layer requests `getState()`, the result is a merge of the OS state and the Runtime Overlays of all apps.

Sources: [`AGENTS.md:70-76`]()

---

## 3. Benchmark Layer (`bench_env/`)

The Benchmark layer is a Python-based framework that treats the browser-based simulator as an environment for AI agents.

### Task Execution Flow
1.  **Environment Setup**: The `Runner` boots the browser and navigates to the simulator URL.
2.  **Task Initialization**: The `BaseTask` calls `__SIM__.reset()` and injects specific initial states.
3.  **Agent Loop**: 
    - The Agent receives a screenshot.
    - The Agent outputs an action (e.g., `CLICK(x, y)`).
    - The `BaseTask` translates this into a `__SIM_INPUT__` call.
4.  **Judging**: After the agent finishes or hits a limit, the `Judge` compares the final state (via `__SIM__.getState()`) against the expected goal.

### Code Entity Mapping
This diagram bridges the Python benchmark classes to the TypeScript simulator globals they interact with.

"Benchmark to Simulator Mapping"
```mermaid
graph LR
    subgraph "Python (bench_env/)"
        T["BaseTask.py"]
        J["Judge.py"]
        A["BaseAgent.py"]
    end

    subgraph "JS Global API (window.)"
        S["__SIM__"]
        I["__SIM_INPUT__"]
        O["__OS__"]
    end

    subgraph "TS Implementation (os/)"
        TM["TaskManager.ts"]
        SS["SystemShell.tsx"]
        OSR["AppStateRegistry.ts"]
    end

    T -- "setup/reset" --> S
    A -- "execute action" --> I
    T -- "nav/lifecycle" --> O
    J -- "getState()" --> S
    
    S -- "queries" --> OSR
    I -- "dispatches to" --> SS
    O -- "controls" --> TM
```
Sources: [`AGENTS.md:7-45`]()

---

## 4. Global API Reference

The simulator exposes several namespaces on the `window` object to allow the Benchmark layer to control the environment.

### `window.__SIM__`
Used for environment orchestration and state extraction.
- `getState()`: Returns the full JSON tree of the OS and all App runtime overlays.
- `reset(config)`: Wipes all state and re-initializes with the provided configuration.
- `setStorageIsolation(mode)`: Configures whether `localStorage` is shared or isolated between tabs.

### `window.__OS__`
Used for simulating system-level user actions.
- `handleBack()`: Triggers the global back-key logic managed by `BackDispatcher`.
- `openApp(appId, options)`: Launches a specific app via `TaskManager`.
- `closeApp(appId)`: Forcibly kills an app and removes it from the task stack.

### `window.__SIM_INPUT__`
Used for injecting low-level touch and keyboard events.
- `tap(x, y)`: Simulates a pointer click.
- `type(text)`: Injects text into the currently focused element.
- `swipe(x1, y1, x2, y2, duration)`: Simulates a drag gesture.

Sources: [`AGENTS.md:7-9`](), [`os/OSContext.tsx:64-100`]()

---

# Page: OS Layer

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

# Page: Task & Activity Management

# Task & Activity Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [apps/Alipay/navigation.ts](apps/Alipay/navigation.ts)

</details>



This page details the implementation of the simulated Android task and activity lifecycle. MobileGym manages application execution through a hierarchical stack of Tasks and Activities, coordinating navigation, back-key dispatching, and cross-app communication via intents.

## Core Architecture

The system distinguishes between **Tasks** (representing a user session or a "stack" of activities) and **Activities** (individual screens or states within an app).

### Task and Activity Entities

*   **Task**: A unit of work that contains an `activityStack`. Each Task is identified by a `taskId` and associated with a `rootAppId` [os/TaskManager.ts:25-33]().
*   **ActivityInstance**: A specific instance of an app's screen within a task, identified by an `activityId` [os/TaskManager.ts:16-23]().
*   **AppNavigator**: A bridge between the OS and the app's internal routing (typically `react-router-dom`). It handles path-based navigation within an activity [os/AppNavigatorRegistry.ts:10-16]().

### Data Flow: System Navigation

The following diagram illustrates how a navigation request flows from the OS layer down to an individual application's router.

**System Navigation Flow**
```mermaid
graph TD
    subgraph "OS Layer"
        OS["window.__OS__.openApp"] --> TM["TaskManager.openApp()"]
        TM --> ANR["AppNavigatorRegistry.navigate()"]
    end

    subgraph "App Layer"
        ANR -- "CustomEvent (mobilegym:navigate)" --> ANH["useAppNavigationHandler"]
        ANH --> MR["MemoryRouter.navigate()"]
    end

    ANH -- "Sync Shadow History" --> HT["HistoryTracker.push()"]
    Sources["os/TaskManager.ts, os/AppNavigatorRegistry.ts, os/hooks/useAppNavigationHandler.ts"]
```
Sources: [os/TaskManager.ts:120-145](), [os/AppNavigatorRegistry.ts:32-55](), [os/hooks/useAppNavigationHandler.ts:70-105]()

---

## TaskManager

The `TaskManager` is the central authority for managing the lifecycle of all apps. It maintains the `tasks` array and the `foregroundTaskId` [os/TaskManager.ts:40-45]().

### Key Functions
*   **`openApp(appId, options)`**: Resolves how to launch an app. It can either resume an existing task, create a new task, or target a specific `taskId` [os/TaskManager.ts:120-145]().
*   **`startActivity(appId, options)`**: Pushes a new `ActivityInstance` onto the current task's stack. If `newTask: true` is provided, it creates a separate task instead [os/TaskManager.ts:173-205]().
*   **`finishActivity(activityId)`**: Pops an activity. If it was the last activity in a task, the system usually returns to the caller (via `launchedByTaskId`) or the Home screen, but the task remains in "Recents" unless explicitly closed [os/TaskManager.ts:225-265]().
*   **`closeApp(taskId)`**: Completely removes a task and its associated state from the system [os/TaskManager.ts:275-290]().

### Launch Modes & Intent Resolution
When an app is launched, the `IntentResolver` determines which activity should handle the request.
*   **`newTask`**: Forces the creation of a fresh Task entry [os/TaskManager.ts:178-180]().
*   **`launchedByTaskId`**: A marker used to track the caller. When the child task finishes, the OS automatically returns focus to this ID [os/TaskManager.ts:246-255]().
*   **`startActivityForResult`**: Uses `IntentResolver` to manage a request-response pattern between apps (e.g., a "Pick Contact" intent) [os/IntentResolver.ts:50-75]().

Sources: [os/TaskManager.ts:40-290](), [os/IntentResolver.ts:10-80]()

---

## BackDispatcher

The `BackDispatcher` manages the hardware "Back" key (or gesture). It uses a priority-based system to ensure that UI overlays (like Dialogs or Keyboards) consume the back event before the application does.

| Priority | Entity | Description |
| :--- | :--- | :--- |
| 1000 | `PermissionDialog` | System-level permission prompts |
| 800 | `SystemShade` | Notification shade / Quick settings |
| 700 | `Keyboard` | Soft keyboard dismissal |
| 100 | `App` | Standard application-level back navigation |

### Implementation Details
*   **Registration**: Components use `BackDispatcher.register(handler, priority)` [os/BackDispatcher.ts:25-35]().
*   **Deduplication**: It includes frame-level deduplication to prevent "double-back" issues when a gesture and a click event fire simultaneously [os/BackDispatcher.ts:55-65]().

Sources: [os/BackDispatcher.ts:1-80](), [AGENTS.md:66-67]()

---

## Navigation & Shadow History

Because `react-router-dom`'s `MemoryHistory` does not expose its internal stack, MobileGym implements a **Shadow History** mechanism to enable advanced features like `popTo`.

### HistoryTracker & PopTo
*   **`HistoryTracker`**: Mirrors the internal state of the `MemoryRouter`. It records every location change within an app [os/utils/memoryHistoryTracker.ts:10-30]().
*   **`memoryHistoryPopTo`**: Uses the shadow stack to calculate how many steps (`n`) to go back to reach a specific route, then calls `navigator.go(-n)` [os/utils/memoryHistoryPopTo.ts:15-40]().

### useAppNavigationHandler
This hook bridges the app and the OS. It registers the app's internal navigator with the `AppNavigatorRegistry` so the OS can trigger internal routes (e.g., when clicking a notification) [os/hooks/useAppNavigationHandler.ts:50-120]().

**Code Entity Mapping: Navigation Registration**
```mermaid
classDiagram
    class AppNavigatorRegistry {
        +navigators: Map
        +register(appId, activityId, navigator)
        +navigate(appId, path, options)
    }
    class useAppNavigationHandler {
        +appId: string
        +activityId: string
        +handleNavigate(path, options)
    }
    class HistoryTracker {
        +entries: string[]
        +push(path)
        +pop()
    }
    
    useAppNavigationHandler ..> AppNavigatorRegistry : "registers via mobilegym:register-navigator"
    useAppNavigationHandler ..> HistoryTracker : "updates on location change"
    AppNavigatorRegistry --> useAppNavigationHandler : "triggers handleNavigate"
```
Sources: [os/AppNavigatorRegistry.ts:1-60](), [os/hooks/useAppNavigationHandler.ts:1-150](), [os/utils/memoryHistoryTracker.ts:1-40]()

---

## App Lifecycle

Apps in MobileGym are not destroyed when backgrounded. Instead, they follow a "CSS-hidden" lifecycle:

1.  **Creation**: `TaskManager` adds the app to the `tasks` list. `SystemShell` mounts the app component.
2.  **Foregrounding**: The `foregroundTaskId` matches the task's ID. The app is visible.
3.  **Backgrounding**: The task remains in the `tasks` list, but is hidden via `display: none` [os/SystemShell.tsx:110-125](). React state is preserved.
4.  **Resizing**: When the keyboard appears, the OS wraps the activity in a container that adjusts its height (`adjustResize`), allowing flexbox layouts to adapt [os/SystemShell.tsx:140-160]().
5.  **Termination**: `closeApp` unmounts the component and clears its runtime state [os/TaskManager.ts:275-290]().

Sources: [os/SystemShell.tsx:100-200](), [os/TaskManager.ts:25-50](), [AGENTS.md:69-70]()

---

# Page: OS State & Persistence

# OS State & Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [apps/Alipay/state.ts](apps/Alipay/state.ts)

</details>



The OS state management system in MobileGym handles global settings, hardware status, permissions, and shared content providers. It utilizes a dual-layer storage model that distinguishes between **persistent state** (survives reloads, stored in `localStorage`) and **volatile state** (reset on reload, kept in memory). This system provides a unified interface for apps to interact with system-level data via `OsStateStore` and various manager facades.

## State Architecture & Storage Split

The OS state is managed by `OsStateStore.ts` using Zustand. The system differentiates between persistent and volatile data to simulate realistic mobile behavior where some settings (like Display brightness) are saved, while others (like temporary connectivity status) might be transient or reset during benchmark iterations.

### Core Store Factories
- **`createOsStore`**: Creates the primary persistent store. It uses `localStorage` to ensure that user preferences and system settings remain consistent across sessions [os/OsStateStore.ts:316-320]().
- **`createVolatileOsStore`**: Creates a non-persistent version of the store. This is primarily used for testing or specific benchmark scenarios where a clean slate is required [os/OsStateStore.ts:322-326]().

### Data Categories
The `OsState` interface is divided into several logical segments:

| Segment | Description | Code Entity |
| :--- | :--- | :--- |
| **Settings** | Global, System, and Secure settings (e.g., Airplane Mode, WiFi, Bluetooth). | `os.settings` [os/OsStateStore.ts:160-164]() |
| **Hardware** | Physical state simulation (Battery level, Charging status). | `os.hardware` [os/OsStateStore.ts:165-168]() |
| **Permissions** | App-specific permission grants (Camera, Location, etc.). | `os.permissions` [os/OsStateStore.ts:169-169]() |
| **Providers** | Shared system databases (Contacts, SMS, Media). | `os.providers` [os/OsStateStore.ts:172-176]() |
| **Clipboard** | System-wide copy-paste buffer. | `os.clipboard` [os/OsStateStore.ts:170-170]() |

**Sources:** [os/OsStateStore.ts:159-180](), [os/OsStateStore.ts:316-326]()

## Manager & Write Facades

Instead of apps modifying the `OsStateStore` directly, the system provides "Managers." These serve as write facades that encapsulate logic for specific hardware or system subsystems.

### Key Managers
1.  **ConnectivityManager**: Controls network states including WiFi, Mobile Data, and Airplane Mode. It ensures that enabling Airplane Mode correctly toggles radio states [os/managers/ConnectivityManager.ts:1-20]().
2.  **BatteryManager**: Simulates battery depletion and charging states. It manages the `level`, `isCharging`, and `powerSaveMode` [os/managers/BatteryManager.ts:1-15]().
3.  **AudioManager**: Handles volume levels for different streams (Ring, Media, Alarm) and ringer modes (Silent, Vibrate, Normal) [os/managers/AudioManager.ts:1-25]().
4.  **DisplayManager**: Manages screen brightness, auto-rotate settings, and font scaling [os/managers/DisplayManager.ts:1-15]().

### Data Flow: OS State Updates

The following diagram illustrates how a System App (like Settings) interacts with the OS State through Managers.

**OS State Interaction Flow**
```mermaid
graph TD
    subgraph "App Space"
        SettingsApp["Settings App"]
    end

    subgraph "OS Layer (Managers)"
        CM["ConnectivityManager"]
        DM["DisplayManager"]
    end

    subgraph "State Layer"
        OSS["OsStateStore (Zustand)"]
        LS[("localStorage")]
    end

    SettingsApp -->|"toggleWiFi()"| CM
    SettingsApp -->|"setBrightness(val)"| DM
    CM -->|"update(settings.global)"| OSS
    DM -->|"update(settings.system)"| OSS
    OSS -.->|"persist"| LS
```
**Sources:** [os/OsStateStore.ts:159-200](), [os/OSContext.tsx:20-50]()

## Shared Content Providers

Shared content represents data that is accessible across multiple apps, such as the contact list or SMS inbox. These are stored within the `os.providers` object.

### ContentResolver
The `ContentResolver` acts as the standard interface for querying and modifying shared data, mimicking the Android `ContentResolver` pattern. It provides methods to interact with:
- **Contacts**: Stored in `os.providers.contacts`. Includes names, numbers, and avatars [os/OsStateStore.ts:173-173]().
- **SMS**: Stored in `os.providers.sms`. Contains the global message database [os/OsStateStore.ts:174-174]().
- **Media**: Stored in `os.providers.media`. Tracks images, videos, and audio files available to the Gallery or Music apps [os/OsStateStore.ts:175-175]().

### Relationship between Entities
The diagram below maps the Natural Language concepts of "System Data" to the specific TypeScript entities in the codebase.

**Code Entity Mapping: OS State**
```mermaid
graph LR
    subgraph "Natural Language Space"
        S1["System Settings"]
        S2["Hardware Status"]
        S3["User Contacts"]
        S4["Permissions"]
    end

    subgraph "Code Entity Space (os/OsStateStore.ts)"
        E1["OsSettings"]
        E2["OsHardware"]
        E3["ContactProvider"]
        E4["PermissionMap"]
    end

    S1 <---> E1
    S2 <---> E2
    S3 <---> E3
    S4 <---> E4

    E1 --- OSS["OsStateStore"]
    E2 --- OSS
    E3 --- OSS
    E4 --- OSS
```
**Sources:** [os/OsStateStore.ts:13-150](), [os/OsStateStore.ts:159-180]()

## Snapshots & Benchmarking

The OS state is a critical component of the benchmark evaluation process. When an agent performs a task, the benchmark environment captures snapshots of the `OsStateStore`.

1.  **State Capture**: The `__SIM__.getState()` API extracts the full OS state tree, including all settings and provider data [AGENTS.md:7-7]().
2.  **Persistence Isolation**: During benchmarks, the system can operate in "isolated" modes where `localStorage` is partitioned per task run to prevent state leakage between different episodes.
3.  **Judging**: The Python judge (`bench_env`) compares the `os_init` snapshot with the `os_final` snapshot to determine if the agent successfully modified system settings (e.g., "Turn on Bluetooth") or provider data (e.g., "Add a new contact").

**Sources:** [AGENTS.md:5-9](), [os/OsStateStore.ts:316-330]()

---

# Page: OS Services

# OS Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [AGENTS.md](AGENTS.md)

</details>



The OS layer provides a suite of singleton services that act as the primary interface between applications and the simulated environment. These services abstract away hardware and platform-level logic, ensuring that app behavior is deterministic, snapshot-ready, and controllable by the benchmark environment.

To maintain simulation integrity, **native browser APIs are strictly banned** in favor of these services. For example, `Date` and `fetch` are prohibited because they would leak the host system's real-time and network state into the benchmark, breaking reproducibility.

## Service Architecture

All services are managed within the OS layer and are typically accessed via hooks or the global `window.__SIM__` and `window.__OS__` APIs.

Title: OS Service Interaction Flow
```mermaid
graph TD
    subgraph "App Layer"
        [App_Component] --> [useService_Hook]
        [App_Logic] --> [Service_Singleton]
    end

    subgraph "OS Layer (Services)"
        [Service_Singleton] --> [OsStateStore]
        [Service_Singleton] --> [Native_Bridge/Mock]
    end

    subgraph "Benchmark Layer"
        [Playwright/Agent] --> [window.__SIM_API]
        [window.__SIM_API] --> [Service_Singleton]
    end

    [Service_Singleton] -.-> |"Prohibited"| [Native_Browser_API]
```
Sources: `AGENTS.md:7-10`(), `os/OSContext.tsx:64-65`()

## Core Services

### TimeService
The `TimeService` is the source of truth for all time-related operations. It replaces the native `Date` object and `performance.now()`.
*   **Why native Date is banned:** Native `Date.now()` returns the host machine's time. In a benchmark, we must be able to "freeze" time or jump to specific timestamps to ensure deterministic evaluation of tasks (e.g., checking if a calendar event was created at the "correct" simulated time).
*   **Key Functions:**
    *   `now()`: Returns the current simulated timestamp.
    *   `format(date, pattern)`: Localized date formatting.
*   **Enforcement:** ESLint rules explicitly forbid `new Date()` and `Date.now()` [AGENTS.md:22-23]().

### NetworkService
Handles simulated connectivity states (WiFi, 4G, Airplane Mode) and data fetching.
*   **Why native fetch is banned:** Apps must not make uncontrolled network requests to the outside world. All requests are routed through the `NetworkService` which can mock responses, use cached snapshots, or route through the `api_gateway.py` proxy [VITE_GW_ALLOW_HOSTS in .env.example:62-63]().
*   **Implementation:** It integrates with `OsStateStore` to react to connectivity toggles (e.g., disabling network if Airplane Mode is on).

### LocationService
Provides simulated GPS coordinates to apps like `Map` and `Weather`.
*   **Injection:** The benchmark environment can inject specific coordinates via `window.__SIM_LOCATION__` [AGENTS.md:7-10]().
*   **Fallback:** Uses `VITE_AMAP_API_KEY` for reverse geocoding (coordinates to addresses) when online, or falls back to offline bundles [.env.example:23-28]().

### AIService
Provides a unified interface for apps to perform "on-device" AI tasks (e.g., smart replies in SMS or image descriptions).
*   **Configuration:** Uses `VITE_AI_BASE_URL` and `VITE_AI_API_KEY` to connect to OpenAI-compatible endpoints [.env.example:44-47]().
*   **Mocking:** If no API key is provided, it returns mock/random replies to ensure app stability during development [.env.example:39-40]().

### FileSystemService (`__SIM_FS__`)
Manages a virtualized storage layer (the `/sdcard/` equivalent).
*   **Structure:** Supports standard directories like `Documents`, `Downloads`, and `Pictures`.
*   **Persistence:** State is tracked in the `OsStateStore` and can be inspected via `__SIM__.getState()` [os/TaskManager.ts:65-66]().

### NotificationService
Handles the lifecycle of system notifications.
*   **Flow:** Apps post notifications -> `NotificationService` updates `OsStateStore` -> `SystemShell` renders them in the status bar/shade.
*   **Data Flow:** Notifications are included in the OS state snapshot for the judge to verify if an app correctly alerted the user.

## Hardware & Display Services

The OS layer manages hardware-level simulations that affect the UI layout and app behavior.

| Service / Manager | Responsibility | Code Entity |
| :--- | :--- | :--- |
| **KeyboardService** | Manages IME state and `adjustResize` layout logic. | `KeyboardService.ts` |
| **DisplayService** | Handles font scaling and screen brightness. | `OsStateStore.ts` |
| **AudioService** | Manages volume levels (Media, Ring, Alarm). | `OsStateStore.ts` |
| **BatteryService** | Simulates battery level and charging state. | `OsStateStore.ts` |

### Display & Font Scaling
The simulator supports dynamic font scaling and display density settings, similar to Android. These are reactive; when a user changes the font size in the `Settings` app, the `SystemShell` updates the root CSS variables, causing all apps to re-render with the new scales.

### Keyboard & `adjustResize`
When the keyboard is invoked:
1.  `KeyboardService` toggles the `data-keyboard-active` attribute on the `SystemShell` [os/SystemShell.tsx:69-70]().
2.  The active Activity is wrapped in a `data-adjust-resize` container which shrinks its height by the keyboard's height [os/SystemShell.tsx:69-70]().
3.  Elements marked with `data-hide-on-keyboard` are automatically hidden via global CSS to save vertical space [os/SystemShell.tsx:69-70]().

## Service State Mapping

Title: Service to Code Entity Mapping
```mermaid
graph LR
    subgraph "Global API (window)"
        SIM["__SIM__"]
        OS["__OS__"]
    end

    subgraph "OS Services (Singletons)"
        Time["TimeService"]
        Loc["LocationService"]
        Net["NetworkService"]
        AI["AIService"]
        FS["FileSystemService"]
    end

    subgraph "State Persistence"
        Store["OsStateStore"]
    end

    SIM --> Time
    SIM --> Loc
    SIM --> FS
    OS --> Net
    
    Time -.-> Store
    Loc -.-> Store
    Net -.-> Store
    FS -.-> Store
```
Sources: `os/OSContext.tsx:64-65`(), `os/TaskManager.ts:65-66`(), `AGENTS.md:7-10`()

## Summary of External Dependencies (.env)

Several services rely on optional environment variables for enhanced functionality:

*   **Google Maps (`VITE_GOOGLE_MAPS_API_KEY`):** Used by `LocationService` and `Map` app for live data fallback [.env.example:16-17]().
*   **QWeather (`VITE_QWEATHER_API_KEY`):** Used by `Weather` app for live forecasts [.env.example:35-36]().
*   **AI Backend (`VITE_AI_BASE_URL`):** Powers the `AIService` [.env.example:44-45]().

Sources:
- `os/OSContext.tsx:64-65`()
- `os/TaskManager.ts:65-66`()
- `os/SystemShell.tsx:69-70`()
- `AGENTS.md:7-10, 22-23`()
- `.env.example:16-17, 23-28, 35-36, 39-40, 44-47, 62-63`()

---

# Page: Apps Layer

# Apps Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [apps/Alipay/AlipayApp.tsx](apps/Alipay/AlipayApp.tsx)
- [apps/Alipay/manifest.ts](apps/Alipay/manifest.ts)

</details>



The **Apps Layer** comprises the simulated application ecosystem within MobileGym. It is divided into third-party applications (located in `apps/`) and system-level applications (located in `system/`). These apps are built using a standardized React-based contract that allows the OS to manage their lifecycles, navigation, and state snapshots for benchmarking.

The layer is designed for **automatic discovery** and **declarative behavior**, ensuring that adding a new app requires zero manual registration in the OS core.

## App Architecture Overview

Every application in MobileGym is a self-contained module. The OS integrates these modules by scanning the filesystem at build time to populate the `appRegistry`.

### Integration & Discovery
The `data/appRegistry.tsx` uses Vite's `import.meta.glob` to automatically find and load app manifests and entry points [os/data/appRegistry.tsx:1-20](). This mechanism ensures that as long as an app follows the folder structure conventions, it is instantly available in the App Drawer and via Intents.

### Visual and Functional Structure
Apps are rendered within a `SystemShell` container. When an app is backgrounded, it remains mounted in the DOM but is hidden via `display: none`, preserving its internal React state [os/SystemShell.tsx:60-75]().

#### App-to-OS Relationship
The following diagram illustrates how an individual app (e.g., Alipay) connects to the OS Layer via standardized hooks and registries.

**App Integration Diagram**
```mermaid
graph TD
    subgraph "App Module (e.g., apps/Alipay/)"
        A["AlipayApp.tsx"] --> B["manifest.ts"]
        A --> C["navigation.declaration.ts"]
        A --> D["state.ts (Zustand)"]
        A --> E["hooks/useAppNavigationHandler"]
    end

    subgraph "OS Layer (os/)"
        F["appRegistry.tsx"] -- "auto-discovers" --> B
        G["AppNavigatorRegistry.ts"] -- "registers" --> E
        H["TaskManager.ts"] -- "manages activity" --> G
        I["OsStateStore.ts"] -- "collects state" --> D
    end

    E -- "syncs history" --> J["HistoryTracker.ts"]
```
Sources: [os/data/appRegistry.tsx:1-20](), [os/hooks/useAppNavigationHandler.ts:1-30](), [apps/Alipay/AlipayApp.tsx:50-55]()

---

## Core Components of the Apps Layer

### 1. App Module Contract
To ensure compatibility with the OS and the benchmark judge, every app must implement a specific file structure. This includes a `manifest.ts` for metadata (package name, icons, intent filters) and a main entry component (e.g., `AlipayApp.tsx`) that uses a `MemoryRouter`.
*   **For details, see [App Module Contract](#3.1)**

### 2. Declarative Navigation System
Navigation in MobileGym is not just about changing URLs; it is a Finite State Machine (FSM) defined in `navigation.declaration.ts`. This allows the system to generate navigation graphs used by agents and judges to understand valid transitions and UI states.
*   **For details, see [Declarative Navigation System](#3.2)**

### 3. App Data & State Model
Apps distinguish between **World Data** (static JSON in `data/` representing a populated world) and **Runtime Overlay** (dynamic state in `state.ts` managed by Zustand). This split allows the benchmark to reset user actions while keeping the large-scale simulated world intact.
*   **For details, see [App Data & State Model](#3.3)**

### 4. Built-in Apps Catalogue
MobileGym comes pre-loaded with a diverse set of apps ranging from social media (WeChat, X) to utility (Maps, Settings) and system tools (FileManager, SMS).
*   **For details, see [Built-in Apps Catalogue](#3.4)**

---

## Code Entity Mapping

The following table and diagram bridge the conceptual "Apps Layer" to specific code entities used during development.

| Concept | Code Entity | Purpose |
| :--- | :--- | :--- |
| **App Metadata** | `AppManifest` [os/types/manifest.ts]() | Defines package name, theme colors, and Intent filters. |
| **Navigation Hook** | `useAppNavigationHandler` [os/hooks/useAppNavigationHandler.ts]() | Connects the app's internal router to the OS Task Manager. |
| **State Persistence** | `createAppStore` [os/utils/createAppStore.ts]() | Factory for Zustand stores that the OS can snapshot. |
| **Interaction** | `useTriggerGestures` [os/hooks/useTriggerGestures.ts]() | Produces `data-trigger-*` attributes for trajectory synthesis. |

**Navigation & Interaction Flow**
```mermaid
graph LR
    subgraph "Navigation Space"
        N1["navigation.declaration.ts"] -- "defines" --> N2["Routes & Transitions"]
        N2 -- "compiled to" --> N3["*_nav_graph.json"]
    end

    subgraph "Runtime Execution"
        R1["useAppNavigationHandler"] -- "intercepts" --> R2["MemoryRouter"]
        R2 -- "updates" --> R3["HistoryTracker.ts"]
        R3 -- "notifies" --> R4["AppNavigatorRegistry.ts"]
    end

    subgraph "UI Space"
        U1["useTriggerGestures"] -- "injects" --> U2["data-trigger-id"]
        U2 -- "captured by" --> U3["Trajectory Synthesis"]
    end
```
Sources: [os/hooks/useAppNavigationHandler.ts:10-50](), [os/hooks/useTriggerGestures.ts:1-25](), [apps/Alipay/manifest.ts:4-55]()

---

## Key Rules for App Development

1.  **No Native Dates:** Apps must use `TimeService` instead of `new Date()` or `Date.now()` to ensure benchmark reproducibility [AGENTS.md:22-23]().
2.  **Resource Isolation:** All strings, colors, and dimensions should be stored in the `res/` folder and accessed via hooks like `useAppStrings` to support i18n and theme switching [AGENTS.md:9-10]().
3.  **State Constraints:** App stores must not use "getters" inside actions, as this interferes with state snapshotting and diffing [os/utils/createAppStore.ts]().
4.  **Back Button:** Apps should never handle the hardware "back" button directly; they must register with the `BackDispatcher` via `useAppNavigationHandler` [os/hooks/useTriggerGestures.ts:74-75]().

**Sources:**
*   [AGENTS.md:5-75]()
*   [os/data/appRegistry.tsx:1-30]()
*   [apps/Alipay/AlipayApp.tsx:1-130]()
*   [apps/Alipay/manifest.ts:1-55]()

---

# Page: App Module Contract

# App Module Contract

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/Alipay/AlipayApp.tsx](apps/Alipay/AlipayApp.tsx)
- [apps/Alipay/components/AlipayNavigationHandler.tsx](apps/Alipay/components/AlipayNavigationHandler.tsx)
- [apps/Alipay/constants.ts](apps/Alipay/constants.ts)
- [apps/Alipay/locale.ts](apps/Alipay/locale.ts)
- [apps/Alipay/manifest.ts](apps/Alipay/manifest.ts)
- [apps/Alipay/navigation.declaration.ts](apps/Alipay/navigation.declaration.ts)
- [apps/Alipay/navigation.types.ts](apps/Alipay/navigation.types.ts)
- [apps/Alipay/res/anim.ts](apps/Alipay/res/anim.ts)
- [apps/Alipay/res/colors.ts](apps/Alipay/res/colors.ts)
- [apps/Alipay/res/dimens.ts](apps/Alipay/res/dimens.ts)
- [apps/Alipay/res/icons.tsx](apps/Alipay/res/icons.tsx)
- [apps/Alipay/res/strings.ts](apps/Alipay/res/strings.ts)
- [apps/Alipay/types.ts](apps/Alipay/types.ts)

</details>



The App Module Contract defines the formal structure and implementation requirements for all applications within the MobileGym simulator. Every app, whether a third-party simulation (in `apps/`) or a system utility (in `system/`), must adhere to these rules to ensure auto-discovery by the Vite build pipeline and correct integration with the OS-layer lifecycle and navigation services.

## 1. Directory Structure and Required Files

Each app module is contained within its own directory. The following files are mandatory for the app to be recognized and functional:

| File | Purpose | Requirement |
|:---|:---|:---|
| `manifest.ts` | Metadata including package name, display name, and theme. | **Required** |
| `*App.tsx` | The entry React component (e.g., `AlipayApp.tsx`). | **Required** |
| `navigation.declaration.ts` | FSM-based navigation graph for the agent. | **Required** |
| `navigation.ts` | Helper functions for programmatic navigation. | **Required** |
| `navigation.types.ts` | Type definitions for the app's routes and actions. | **Required** |
| `state.ts` | Zustand store for runtime state and world data overlay. | Optional |
| `res/` | Directory for resources (icons, strings, colors, dimens). | Recommended |

### 1.1. Manifest Configuration
The `manifest.ts` file exports an `AppManifest` object. It defines the identity of the app and its visual parameters.
- **`packageName`**: Unique Android-style identifier [apps/Alipay/manifest.ts:6-6]().
- **`type`**: Usually `'plugin'` for standard apps [apps/Alipay/manifest.ts:11-11]().
- **`theme`**: Defines primary/secondary colors and status bar styles used by the OS to style the window chrome [apps/Alipay/manifest.ts:16-28]().
- **`intentFilters`**: Defines deep-link entry points and their parameters [apps/Alipay/manifest.ts:29-54]().

## 2. Navigation Integration

Apps must use `react-router-dom`'s `MemoryRouter` to manage internal history without affecting the browser's URL bar.

### 2.1. The Navigation Handler
Every app must include a navigation handler component (e.g., `AlipayNavigationHandler.tsx`) that bridges the app's internal router with the OS-layer `AppNavigatorRegistry`.

**Key Responsibilities:**
1.  **Back Press Handling**: Detects if the internal history stack can go back; otherwise, it yields to the OS [apps/Alipay/components/AlipayNavigationHandler.tsx:22-32]().
2.  **Activity Registration**: Registers the `navigate` and `back` functions to the OS using the `activityId` provided by `useActivityContext` [apps/Alipay/components/AlipayNavigationHandler.tsx:35-45]().
3.  **App Lifecycle Hook**: Uses `useAppNavigationHandler` to register global app-level navigation behaviors [apps/Alipay/components/AlipayNavigationHandler.tsx:48-48]().

### 2.2. Navigation Flow Diagram

Title: App-to-OS Navigation Bridge
```mermaid
graph TD
    subgraph "App Module Space"
        [AppEntry] --> [MemoryRouter]
        [MemoryRouter] --> [NavigationHandler]
        [NavigationHandler] -- "useLocation()" --> [RouteObserver]
        [NavigationHandler] -- "useNavigate()" --> [InternalNavigator]
    end

    subgraph "OS Layer Space"
        [AppNavigatorRegistry] -- "registerActivity(activityId, ...)" --- [NavigationHandler]
        [BackDispatcher] -- "dispatch()" --> [AppNavigatorRegistry]
    end

    [InternalNavigator] -- "navigate(-1)" --> [MemoryRouter]
    [BackDispatcher] -- "System Back Key" --> [OS_Layer]
```
Sources: [apps/Alipay/components/AlipayNavigationHandler.tsx:35-45](), [apps/Alipay/AlipayApp.tsx:12-12]()

## 3. Resource Conventions

To maintain consistency and support the `bench_env` speed-up mechanisms, resources follow AOSP-like naming conventions.

### 3.1. Colors and Dimensions
- **Colors**: Defined in `res/colors.ts`. Tier-1 semantic colors are in the manifest, while Tier-2 component-specific colors reside here [apps/Alipay/res/colors.ts:1-3]().
- **Dimensions**: Defined in `res/dimens.ts`. All pixel values (icons, margins, heights) must be exported here to allow for layout analysis [apps/Alipay/res/dimens.ts:1-43]().
- **CSS Injection**: Themes and dimensions are converted to CSS variables at the root of the app using `themeToCssVars` and `dimensToCssVars` [apps/Alipay/AlipayApp.tsx:3-3]().

### 3.2. Animations
Animations are abstracted into `res/anim.ts`. This allows the benchmark environment to override durations (e.g., setting all durations to `0ms`) to accelerate agent execution without waiting for UI transitions [apps/Alipay/res/anim.ts:1-11]().

### 3.3. Icons and Strings
- **Icons**: Lucide-react is the standard library. Icons are mapped to semantic names (e.g., `IcTabHome`) in `res/icons.tsx` [apps/Alipay/res/icons.tsx:98-103]().
- **Strings**: Stored in `res/strings.ts`. Apps must support localization via a `useLocale` hook that checks both app-specific settings and OS-level language [apps/Alipay/locale.ts:8-13]().

## 4. Implementation Contract

Title: App Module Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Concept"
        A["App Metadata"]
        B["UI Components"]
        C["Navigation Logic"]
        D["Styles & Assets"]
    end

    subgraph "Code Entity Space"
        A1["manifest.ts: AppManifest"]
        B1["*App.tsx: React.FC"]
        C1["navigation.declaration.ts: NAVIGATION_DECLARATION"]
        C2["NavigationHandler.tsx: useAppNavigationHandler"]
        D1["res/colors.ts: colors"]
        D2["res/dimens.ts: dimens"]
    end

    A --- A1
    B --- B1
    C --- C1
    C --- C2
    D --- D1
    D --- D2
```
Sources: [apps/Alipay/manifest.ts:4-55](), [apps/Alipay/AlipayApp.tsx:83-130](), [apps/Alipay/navigation.declaration.ts:9-10](), [apps/Alipay/res/dimens.ts:2-43]()

### 4.1. Auto-Discovery
The system discovers apps using Vite's `import.meta.glob`. Any directory in `apps/` or `system/` containing a `manifest.ts` and a corresponding `App.tsx` is automatically bundled and registered into the `IntentResolver`.

### 4.2. UI State Tagging
To enable the benchmark agent to "see" the UI correctly, components must use specific data attributes:
- `data-action`: For elements that trigger non-navigational actions [apps/Alipay/navigation.types.ts:51-53]().
- `data-scroll-container`: To mark scrollable areas [apps/Alipay/navigation.types.ts:98-100]().
- `bindTap`: A helper hook (e.g., `useAlipayGestures`) that applies `data-trigger` attributes for trajectory synthesis [apps/Alipay/AlipayApp.tsx:110-118]().

Sources: [apps/Alipay/AlipayApp.tsx:1-130](), [apps/Alipay/components/AlipayNavigationHandler.tsx:1-51](), [apps/Alipay/manifest.ts:1-55](), [apps/Alipay/navigation.declaration.ts:1-25](), [apps/Alipay/res/anim.ts:1-11](), [apps/Alipay/res/dimens.ts:1-43](), [apps/Alipay/res/icons.tsx:1-225]().

---

# Page: Declarative Navigation System

# Declarative Navigation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [apps/Alipay/navigation.declaration.ts](apps/Alipay/navigation.declaration.ts)
- [apps/Alipay/navigation.ts](apps/Alipay/navigation.ts)

</details>



The Declarative Navigation System is a Finite State Machine (FSM) based framework used by apps in MobileGym to define their navigation structure, UI states, and available actions. This system decouples the app's logical flow from its React implementation, enabling the automated generation of navigation graphs and action tasks used for benchmark orchestration and agent training [AGENTS.md:7-9]().

## Core Concepts

The system is defined primarily in `navigation.declaration.ts` within each app folder. It uses a structured schema to describe how an app moves between different views and what users can do in those views.

### Navigation Declaration Schema
The `NAVIGATION_DECLARATION` object is the central configuration for an app's navigation [apps/Alipay/navigation.declaration.ts:9-10]().

*   **Routes**: Defines the mapping between URL paths and React components. Each route includes `uiStates` to represent discrete logical states within the same component (e.g., a page with a modal open) [apps/Alipay/navigation.declaration.ts:12-25]().
*   **UI States**: Named states (e.g., `home.base`, `settings.payment.fastPay.modal.agreement`) that are identified by specific query parameters (`search`) [apps/Alipay/navigation.declaration.ts:154-167, 217-217]().
*   **Transitions**: Explicitly named edges in the FSM. Each transition defines a `from` state (or `*` for global), a `to` path, and the navigation `mode` (`push` or `replace`) [apps/Alipay/navigation.ts:19-25]().
*   **Actions**: Interactive elements available within a specific `uiState`. Actions define a `behavior` (e.g., `toggle`, `select`, `input`) and an optional `paramsSchema` for parameterized interactions [apps/Alipay/navigation.declaration.ts:159-165, 223-230]().
*   **DataSource**: (Optional) Links the navigation graph to the app's world data, allowing the graph to include dynamic entities like contact IDs or message threads.

### State and Transitions Logic
Transitions can be conditional, using a `cases` array with logic operators (`and`, `or`, `not`, `eq`, `exists`) to determine the target destination based on runtime parameters or current URL state [apps/Alipay/navigation.ts:188-210]().

**Sources:** [apps/Alipay/navigation.declaration.ts:1-25](), [apps/Alipay/navigation.ts:13-67, 188-210](), [os/hooks/useAppNavigationHandler.ts:1-10]()

---

## Data Flow: From Declaration to Runtime

The following diagram illustrates how the static declaration is transformed into artifacts and used by the React runtime.

### Navigation Pipeline
```mermaid
graph TD
    subgraph "Design Time"
        Decl["navigation.declaration.ts"] -- "scripts/build_nav_artifacts.mjs" --> Artifacts
        subgraph "Artifacts (public/)"
            Graph["*_nav_graph.json"]
            Tasks["*_action_tasks.json"]
        end
        Decl -- "scripts/check_navigation_declaration_consistency.mjs" --> Validation["Validation Report"]
    end

    subgraph "Runtime (React App)"
        UI["App Components"] -- "useAppNavigate().go(transitionId)" --> Navigator["navigation.ts"]
        Navigator -- "lookup" --> Decl
        Navigator -- "navigate()" --> RR["react-router-dom"]
    end

    subgraph "OS Layer"
        RR -- "onLocationChange" --> Tracker["HistoryTracker"]
        Tracker -- "sync" --> OS["TaskManager"]
    end
```
**Sources:** [AGENTS.md:24-35](), [apps/Alipay/navigation.ts:13-25](), [os/hooks/useAppNavigationHandler.ts:1-15](), [.gitignore:38-43]()

---

## Artifact Generation Pipeline

The system includes a build pipeline to transform TypeScript declarations into JSON artifacts used by the Python benchmark environment (`bench_env`).

### `build_nav_artifacts.mjs`
This script processes an app's declaration to generate:
1.  **`*_nav_graph.json`**: A complete directed graph of the app's navigation states.
2.  **`*_action_tasks.json`**: A list of possible tasks derived from the actions defined in the UI states.

Usage:
```bash
node scripts/build_nav_artifacts.mjs <AppName>
```
[AGENTS.md:24-35]()

### `check_navigation_declaration_consistency.mjs`
A validation tool that ensures:
*   All `from` paths in transitions exist in the `routes` array.
*   All `to` paths are valid.
*   Transitions do not lead to "dead ends" unless explicitly intended.
*   Action IDs are unique within the app scope.

[AGENTS.md:37-41]()

**Sources:** [AGENTS.md:24-41](), [.gitignore:38-43]()

---

## Runtime Navigation API

Apps do not use `useNavigate` from `react-router-dom` directly. Instead, they use the `useAppNavigate` hook, which wraps the declarative logic [apps/Alipay/navigation.ts:13-17]().

### `go(id, params, options)`
The `go` function executes a named transition [apps/Alipay/navigation.ts:19-23]().
1.  **Validation**: Checks if the transition is allowed from the current `location.pathname` [apps/Alipay/navigation.ts:31-35]().
2.  **Case Resolution**: Evaluates `cases` to find the correct destination [apps/Alipay/navigation.ts:37-40]().
3.  **Param Injection**: Replaces `:param` placeholders in the path and constructs `URLSearchParams` [apps/Alipay/navigation.ts:43-56]().
4.  **History Management**: Supports `popTo` to clear segments of the history stack before navigating [apps/Alipay/navigation.ts:58-61]().

### `back(steps)`
A wrapper around the standard back navigation, integrated with the OS-level `BackDispatcher` [apps/Alipay/navigation.ts:69-71]().

### Navigation Entity Mapping
```mermaid
graph LR
    subgraph "Code Entity Space"
        H_Go["useAppNavigate.go()"]
        H_Back["useAppNavigate.back()"]
        DECL["NAVIGATION_DECLARATION"]
        HT["HistoryTracker"]
        BD["BackDispatcher"]
    end

    subgraph "Natural Language / Logic Space"
        H_Go -- "Triggers" --> Trans["FSM Transition"]
        DECL -- "Defines" --> States["UI States"]
        H_Back -- "Signals" --> OS_Back["System Back Event"]
        HT -- "Maintains" --> Shadow["Shadow History Stack"]
        BD -- "Prioritizes" --> Intercept["Back Interception"]
    end
    
    H_Go -.-> DECL
    HT -.-> BD
```
**Sources:** [apps/Alipay/navigation.ts:13-74](), [os/hooks/useAppNavigationHandler.ts:1-15](), [os/utils/memoryHistoryPopTo.ts:1-10]()

---

## Key Files and Classes

| File | Role |
| :--- | :--- |
| `navigation.declaration.ts` | The "Source of Truth" for the app's FSM [apps/Alipay/navigation.declaration.ts:1-10](). |
| `navigation.ts` | Implementation of `useAppNavigate` and transition evaluation logic [apps/Alipay/navigation.ts:13-17](). |
| `navigation.types.ts` | TypeScript interfaces for routes, transitions, and conditions [apps/Alipay/navigation.declaration.ts:1-1](). |
| `useAppNavigationHandler.ts` | OS-level hook that synchronizes the app's internal router with the `TaskManager` [os/hooks/useAppNavigationHandler.ts:1-5](). |
| `HistoryTracker.ts` | Maintains a shadow stack of navigation entries since `react-router-dom` MemoryRouter does not expose them [os/hooks/useAppNavigationHandler.ts:5-10](). |

**Sources:** [apps/Alipay/navigation.declaration.ts:1-10](), [apps/Alipay/navigation.ts:1-17](), [os/hooks/useAppNavigationHandler.ts:1-15]()

---

# Page: App Data & State Model

# App Data & State Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [apps/Alipay/data/defaults.json](apps/Alipay/data/defaults.json)
- [apps/Alipay/data/index.ts](apps/Alipay/data/index.ts)
- [apps/Alipay/state.ts](apps/Alipay/state.ts)

</details>



The MobileGym platform employs a dual-layer data architecture designed to balance large-scale world-building with granular, persistent runtime state. This model ensures that apps can handle extensive static data (like thousands of product listings or chat histories) while maintaining a lightweight, serializable state for benchmark snapshots and persistence.

## Two-Layer Data Architecture

Data in a MobileGym app is split between **World Data** and the **Runtime Overlay**.

### 1. World Data (Static/Read-Mostly)
World data consists of large JSON structures representing the "pre-filled" state of the simulated world.
*   **Location**: `apps/<AppName>/data/defaults.json` [[apps/Alipay/data/defaults.json:1-10]]().
*   **Characteristics**: High volume, read-mostly, and contains complex relationships.
*   **Processing**: Loaded via `apps/<AppName>/data/index.ts` where relative timestamps (e.g., `"-3h"`) are resolved into absolute Unix timestamps using `TimeService.resolveDataTimestamp` [[apps/Alipay/data/index.ts:28-32]]().
*   **Snapshot Behavior**: Excluded from `__SIM__.getState()` snapshots to keep them performant and diffable [[AGENTS.md:65-65]]().

### 2. Runtime Overlay (Zustand Store)
The runtime overlay captures user modifications, settings, and volatile session data.
*   **Location**: `apps/<AppName>/state.ts` [[apps/Alipay/state.ts:1-1]]().
*   **Implementation**: Built using `createAppStoreWithActions`, a wrapper around Zustand [[apps/Alipay/state.ts:1-1]]().
*   **Persistence**: Automatically persisted to `localStorage` (via the OS layer's `AppStateRegistry`) [[AGENTS.md:70-70]]().
*   **Snapshot Behavior**: Included in snapshots. This is the primary data source for the **Judge System** to determine if a task was completed (e.g., checking if a balance decreased or a setting toggled) [[AGENTS.md:65-65]]().

### Data Flow Diagram
The following diagram illustrates how static JSON data is transformed into a live, observable state.

**Data Initialization & Flow**
```mermaid
graph TD
    subgraph "Static Assets"
        JSON["defaults.json"]
        CONST["constants.ts"]
    end

    subgraph "Data Processing (data/index.ts)"
        TS["TimeService.resolveDataTimestamp"]
        ENRICH["enrichTransferRecord()"]
        RESOLVE["resolveById()"]
    end

    subgraph "Runtime State (state.ts)"
        STORE["Zustand Store (AlipayStoreState)"]
        ACT["Actions (AlipayActions)"]
    end

    JSON --> TS
    TS --> ENRICH
    CONST --> RESOLVE
    ENRICH --> RESOLVE
    RESOLVE -->|"Initial State"| STORE
    ACT -->|"Update"| STORE
    STORE -->|"Snapshot"| SIM["__SIM__.getState()"]
```
Sources: [apps/Alipay/data/index.ts:1-74](), [apps/Alipay/state.ts:179-199](), [AGENTS.md:65-70]()

---

## State Implementation & Rules

### Store Structure
Each app defines an interface for its state and its actions. The state is initialized by merging the processed `ALIPAY_CONFIG` (from `data/index.ts`) into the `initialState` [[apps/Alipay/state.ts:179-199]]().

### Key Constraints
1.  **No Getters in Actions**: Actions must be pure setters or transformers. They should not rely on `get()` to read current state for logic that could be handled by the subscriber or a selector [[apps/Alipay/state.ts:125-175]]().
2.  **Time Handling**: Apps must never use `new Date()`. All time-related operations must go through `TimeService` to ensure consistency with the simulator's clock [[AGENTS.md:22-22]]().
3.  **Ephemeral State**: Certain fields (like `transferDraft`) are marked as ephemeral and may be excluded from long-term persistence, though they remain in the runtime store [[apps/Alipay/state.ts:119-121]]().

### State Interface Example
| Field | Type | Role |
| :--- | :--- | :--- |
| `userInfo` | `Object` | User profile details [[apps/Alipay/state.ts:95-95]]() |
| `balance` | `Object` | Financial state for transaction tasks [[apps/Alipay/state.ts:97-97]]() |
| `settings` | `AlipaySettings` | Nested UI and system preferences [[apps/Alipay/state.ts:111-111]]() |
| `transferRecords` | `Array` | History of all financial movements [[apps/Alipay/state.ts:98-98]]() |

Sources: [apps/Alipay/state.ts:94-121](), [AGENTS.md:22-22]()

---

## Snapshots and Judging

The benchmark layer uses the state model to evaluate Agent performance through **State Diffing**.

1.  **Initial Snapshot**: Taken via `__SIM__.getState()` before the Agent begins the task [[AGENTS.md:65-65]]().
2.  **Final Snapshot**: Taken after the Agent signals completion (e.g., via `ANSWER` action).
3.  **Diffing**: The `bench_env` judge compares specific paths in the app's state tree (e.g., `apps.Alipay.balance.total`) against `expected_changes` defined in the task [[apps/Alipay/state.ts:97-97]]().

### Code Entity Mapping
The following diagram maps the conceptual "Judging" process to the actual code entities in the state model.

**State Snapshot & Judging Mechanism**
```mermaid
sequenceDiagram
    participant B as bench_env (Python)
    participant S as window.__SIM__ (JS API)
    participant R as AppStateRegistry
    participant A as AlipayStore (state.ts)

    B->>S: getState()
    S->>R: getAllAppStates()
    R->>A: getState()
    A-->>B: { apps: { Alipay: { balance: 1000 } } } (Init)
    
    Note over B, A: Agent Performs Actions
    
    B->>S: getState()
    A-->>B: { apps: { Alipay: { balance: 800 } } } (Final)
    
    B->>B: Diff(Init, Final)
    Note right of B: Check if balance decreased by 200
```
Sources: [AGENTS.md:7-9](), [AGENTS.md:65-70](), [apps/Alipay/state.ts:94-121]()

---

## App Data Directory Structure

Standardized files within `apps/<AppName>/`:

*   **`data/defaults.json`**: The raw "World Data" [[apps/Alipay/data/defaults.json:1-10]]().
*   **`data/index.ts`**: The "Hydrator" that converts raw JSON and constants into a processed configuration [[apps/Alipay/data/index.ts:63-74]]().
*   **`state.ts`**: The "Runtime Store" defining the Zustand state, actions, and persistence logic [[apps/Alipay/state.ts:1-1]]().
*   **`types.ts`**: TypeScript interfaces shared between the data and state layers [[apps/Alipay/state.ts:4-14]]().

Sources: [apps/Alipay/data/index.ts:1-74](), [apps/Alipay/state.ts:1-175]()

---

# Page: Built-in Apps Catalogue

# Built-in Apps Catalogue

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/Alipay/AlipayApp.tsx](apps/Alipay/AlipayApp.tsx)
- [apps/Alipay/pages/BankCardsPage.tsx](apps/Alipay/pages/BankCardsPage.tsx)
- [apps/Alipay/pages/BillsPage.tsx](apps/Alipay/pages/BillsPage.tsx)
- [apps/Alipay/pages/ChatPage.tsx](apps/Alipay/pages/ChatPage.tsx)
- [apps/Alipay/pages/FinancePage.tsx](apps/Alipay/pages/FinancePage.tsx)
- [apps/Alipay/pages/HomePage.tsx](apps/Alipay/pages/HomePage.tsx)
- [apps/Alipay/pages/MessagesPage.tsx](apps/Alipay/pages/MessagesPage.tsx)
- [apps/Alipay/pages/MyPage.tsx](apps/Alipay/pages/MyPage.tsx)
- [apps/Alipay/pages/PayPage.tsx](apps/Alipay/pages/PayPage.tsx)
- [apps/Alipay/pages/ReceivePage.tsx](apps/Alipay/pages/ReceivePage.tsx)
- [apps/Alipay/pages/ScanPage.tsx](apps/Alipay/pages/ScanPage.tsx)
- [apps/Alipay/pages/SettingsPage.tsx](apps/Alipay/pages/SettingsPage.tsx)
- [apps/Alipay/pages/TransferPage.tsx](apps/Alipay/pages/TransferPage.tsx)
- [apps/Alipay/pages/YuebaoPage.tsx](apps/Alipay/pages/YuebaoPage.tsx)

</details>



This page provides a technical survey of the simulated applications within MobileGym. The codebase distinguishes between **Third-party Apps** (located in `apps/`), which simulate complex commercial ecosystems, and **System Apps** (located in `system/`), which provide core OS utility and management functions.

## 1. Third-Party Apps (`apps/`)

These applications are high-fidelity simulations of major mobile platforms, featuring complex navigation graphs, multi-layered state models, and integration with OS services.

### 1.1 Alipay
Alipay is the most complex application in the catalogue, serving as a "Super App" that integrates financial services, social networking, and commerce.

*   **Key Components**:
    *   `AlipayApp.tsx`: Main entry point using `MemoryRouter` to manage a multi-tab interface (Home, Finance, Video, Messages, Me) [apps/Alipay/AlipayApp.tsx:83-100]().
    *   `state.ts`: Manages a comprehensive financial and social state, including `bankCards`, `transferRecords`, `chatHistory`, and `balance` [apps/Alipay/state.ts:14-14]().
    *   **Financial Flow**: Implements complex sub-pages for `BankCardsPage` [apps/Alipay/pages/BankCardsPage.tsx:10-10](), `BillsPage` with filtering logic [apps/Alipay/pages/BillsPage.tsx:89-89](), and `TransferPage` for peer-to-peer payments.
    *   **Social Engine**: Features a `ChatPage` [apps/Alipay/pages/ChatPage.tsx:29-29]() and `MessagesPage` [apps/Alipay/pages/MessagesPage.tsx:35-35]() that support real-time state updates for message delivery and read receipts [apps/Alipay/pages/ChatPage.tsx:52-54]().

**Natural Language to Code Entity Mapping: Alipay Financials**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Check my balance"]
        B["Look at recent bills"]
        C["Manage bank cards"]
    end

    subgraph "Code Entity Space"
        A --> A1["useAlipayStore.balance"]
        B --> B1["BillsPage.tsx"]
        C --> C1["BankCardsPage.tsx"]
        
        B1 --> B2["recordMatchesBillFilters()"]
        C1 --> C2["useAlipayStore.bankCards"]
    end
```
Sources: `[apps/Alipay/AlipayApp.tsx]()`, `[apps/Alipay/pages/BankCardsPage.tsx]()`, `[apps/Alipay/pages/BillsPage.tsx]()`, `[apps/Alipay/state.ts]()`.

### 1.2 Other Major Third-Party Apps
| App | Key Technical Feature | Data Structure |
| :--- | :--- | :--- |
| **Bilibili** | Video feed simulation & comment nesting | `videoList`, `danmakuData` |
| **eBay** | E-commerce checkout & bidding flow | `cartItems`, `orderHistory` |
| **Map** | POI search & route navigation simulation | `locationHistory`, `savedPlaces` |
| **Railway12306** | Complex ticket booking & seat selection | `tickets`, `passengerList` |
| **RedBook** | Content discovery & image carousel | `postDetails`, `collectionFolders` |
| **Spotify** | Audio playback state & playlist management | `playbackState`, `playlists` |
| **WeChat** | Social graph & Moments simulation | `contacts`, `moments`, `chats` |

---

## 2. System Apps (`system/`)

System apps are integral to the OS layer, often acting as the UI front-end for OS-level providers (e.g., `ContactsProvider`, `SmsProvider`).

### 2.1 Settings
The `Settings` app provides the interface for modifying `OsStateStore`. It handles connectivity (Wi-Fi, Bluetooth), display (Dark Mode, Brightness), and application permissions.
*   **Implementation**: Utilizes `OsStateStore.ts` to persist global configuration.
*   **Page Structure**: Includes sub-pages for `NetworkSettings`, `DisplaySettings`, and `AppManagement`.

### 2.2 Contacts & SMS
These apps interact directly with the OS `ContentResolver` to perform CRUD operations on shared user data.
*   **Contacts**: Manages `Contact` entities. Features search and group categorization.
*   **Sms**: Simulates a threaded messaging interface. It listens to the `SmsGateway` for incoming simulated messages.

### 2.3 AnswerSheet
A specialized system utility used for "Grounded Evaluation" in benchmarks.
*   **Purpose**: Provides a UI for the agent to submit final answers to task objectives.
*   **Mechanism**: Maps `answer_fields` defined in a task to form inputs, which are then captured in the `JudgeInput` [bench_env/judge.py]().

**Data Flow: System App to OS Provider**
```mermaid
sequenceDiagram
    participant U as User/Agent
    participant A as ContactsApp
    participant R as ContentResolver
    participant P as ContactsProvider

    U->>A: "Add New Contact"
    A->>R: insert("content://contacts", data)
    R->>P: handleInsert(data)
    P->>P: Update OsStateStore
    P-->>A: Notify Change
    A-->>U: Refresh UI
```
Sources: `[os/OsStateStore.ts]()`, `[system/Contacts/ContactsApp.tsx]()`.

---

## 3. Common Technical Patterns

Across both `apps/` and `system/`, several architectural patterns are enforced:

### 3.1 Gesture Binding
Apps do not use standard HTML `onClick`. Instead, they use `useAppGestures` (or app-specific wrappers like `useAlipayGestures`) to bind semantic actions to DOM elements [apps/Alipay/hooks/useAlipayGestures.ts]().
*   **`bindTap(actionId, params)`**: Associates a tap with a navigation or state action [apps/Alipay/pages/HomePage.tsx:54-54]().
*   **`bindBack()`**: Standardizes the back-button behavior within the app's internal history [apps/Alipay/pages/PayPage.tsx:14-16]().

### 3.2 Localization
Apps use a custom hook (e.g., `useAlipayStrings`) that reacts to the OS-level locale setting [apps/Alipay/hooks/useAlipayStrings.ts]().
*   Strings are stored in `res/values/strings.json` or `locale/` directories.
*   The `localizeServiceName` utility is frequently used to translate dynamic content like service names or bank names [apps/Alipay/utils/localizeCatalog.ts:8-8]().

### 3.3 Themed UI Constants
Visual consistency is maintained via `res/` directories within each app:
*   `colors.ts`: Defines `colors` and `colorsDark` for theme switching [apps/Alipay/res/colors.ts]().
*   `dimens.ts`: Standardizes margins, paddings, and icon sizes [apps/Alipay/res/dimens.ts]().
*   `icons.tsx`: A central repository of SVG components used throughout the app [apps/Alipay/res/icons.tsx]().

Sources: `[apps/Alipay/AlipayApp.tsx:8-13]()`, `[apps/Alipay/pages/HomePage.tsx:14-15]()`, `[apps/Alipay/utils/localizeCatalog.ts]()`.

---

# Page: Benchmark Layer (bench_env)

# Benchmark Layer (bench_env)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/designing-bench-task/SKILL.md](.claude/skills/designing-bench-task/SKILL.md)
- [.claude/skills/testing-bench-task/SKILL.md](.claude/skills/testing-bench-task/SKILL.md)
- [.claude/skills/writing-bench-task-judge/SKILL.md](.claude/skills/writing-bench-task-judge/SKILL.md)
- [.gitignore](.gitignore)

</details>



The `bench_env` layer is the evaluation and orchestration framework of MobileGym. It provides the Python-based infrastructure required to run autonomous agents against the simulated mobile environment, verify their actions through a rigorous judging system, and manage large-scale benchmark execution.

While the **OS Layer** and **Apps Layer** provide the "world," `bench_env` provides the "exam" and the "proctor." It abstracts away the complexity of browser automation (via Playwright) and state snapshotting, allowing researchers to focus on agent performance and task design.

### Core Architecture

The benchmark layer operates as a closed-loop system where the **Runner** orchestrates the lifecycle of an episode, the **Agent** interacts with the environment, and the **Judge** evaluates the outcome based on state diffs.

#### System Flow Diagram
The following diagram illustrates how Python-side entities in `bench_env` interact with the TypeScript-side simulator.

**Benchmark Orchestration Flow**
```mermaid
graph TD
    subgraph "Python Space (bench_env)"
        Runner["Runner (bench_env.run)"]
        Agent["BaseAgent (bench_env.agent)"]
        Task["BaseTask (bench_env.task)"]
        Judge["Judge System"]
    end

    subgraph "Simulator Space (Browser)"
        Sim["__SIM__ (Window API)"]
        OS["__OS__ (OS Layer)"]
        Apps["App Stores (Zustand)"]
    end

    Runner -->|1. Setup| Task
    Task -->|2. _prepare()| Sim
    Runner -->|3. Loop| Agent
    Agent -->|4. act()| Sim
    Sim -->|5. Update| OS
    OS -->|6. Update| Apps
    Runner -->|7. Final State| Judge
    Judge -->|8. check_goals()| Task
    Task -->|9. Score| Runner
```
**Sources:** [.claude/skills/writing-bench-task-judge/SKILL.md:10-60](), [bench_env/docs/REFERENCE.md]()

---

### Key Subsystems

#### 1. Running Benchmarks
The orchestration engine handles task sampling, agent-environment loops, and result persistence. It supports multiple execution modes, including serial, parallel, and multi-process runners to scale evaluation across hundreds of tasks.
*   **Key Entities:** `bench_env.run` CLI, `Runner` classes, `results.jsonl`.
*   **For details, see [Running Benchmarks](#4.1)**.

#### 2. Task Authoring
Tasks are defined using a "design-before-code" workflow. Each task inherits from base classes like `CriteriaTask` or `AnswerTask` and implements hooks for environment preparation and state sampling. Tasks are categorized by difficulty (L1-L4) and capability tags.
*   **Key Entities:** `BaseTask`, `_prepare()`, `_sample()`, `app.py` accessors.
*   **For details, see [Task Authoring](#4.2)**.

#### 3. Judge System
The judging system uses a **CRUD (Create, Read, Update, Delete)** strategy to evaluate agent success. It compares the `initial_state` (before agent action) with the `final_state` to detect changes, using fuzzy matchers for natural language answers and structured data.
*   **Key Entities:** `JudgeInput`, `JudgeResult`, `check_goals()`, `match_value()`.
*   **For details, see [Judge System](#4.3)**.

#### 4. Task Testing
To ensure judge reliability, MobileGym enforces a strict offline testing matrix. Every task must have paired positive and negative cases that exercise realistic failure modes (e.g., partial completion, wrong target, or "hallucinated" answers).
*   **Key Entities:** `OFFLINE_JUDGE_POSITIVE_CASES`, `OFFLINE_JUDGE_NEGATIVE_CASES`.
*   **For details, see [Task Testing](#4.4)**.

#### 5. Agent Adapters
Agents are integrated via a unified `BaseAgent` interface. This abstraction allows the same benchmark to run against diverse models (OpenAI, local LLMs) or specialized mobile agents (AutoGLM, UI-TARS) by mapping their outputs to a standard `Action` enum.
*   **Key Entities:** `BaseAgent`, `Action` (CLICK, TYPE, etc.), `LLMClient`.
*   **For details, see [Agent Adapters](#4.5)**.

#### 6. Task Splits & Catalogue
MobileGym includes a canonical set of 416 tasks across various app suites and cross-app scenarios. The split system manages whitelists for training, testing, and high-risk (payment) evaluation.
*   **Key Entities:** `bench_env/splits/`, `task_listing.py`, `--list-md`.
*   **For details, see [Task Splits & Catalogue](#4.6)**.

---

### Entity Mapping: Natural Language to Code

This table maps benchmark concepts to their implementation counterparts in the `bench_env` directory.

| Concept | Code Entity | Purpose |
| :--- | :--- | :--- |
| **The Prover** | `check_goals()` | Method in task classes that returns `passed=True/False`. |
| **The Evidence** | `JudgeInput` | Container for `apps_init` and `apps` (final) state snapshots. |
| **The Delta** | `expected_changes` | List of state paths allowed to change during a task. |
| **The Actor** | `BaseAgent.act()` | Method where agents receive observations and return actions. |
| **The Environment** | `Playwright` | Used by runners to bridge Python to the browser runtime. |

**Entity Association Diagram**
```mermaid
classDiagram
    class BaseTask {
        +_prepare()
        +_sample()
        +check_goals(input: JudgeInput)
    }
    class JudgeInput {
        +dict apps_init
        +dict apps
        +str answer
    }
    class BaseAgent {
        +act(obs)
        +parse_response(res)
    }
    class Runner {
        +run_episode()
        +save_trajectory()
    }

    BaseTask <|-- CriteriaTask
    BaseTask <|-- AnswerTask
    Runner --> BaseTask : configures
    Runner --> BaseAgent : invokes
    BaseTask --> JudgeInput : consumes
```
**Sources:** [.claude/skills/writing-bench-task-judge/SKILL.md:23-35](), [.claude/skills/designing-bench-task/SKILL.md:18-24](), [bench_env/docs/REFERENCE.md]()

---

# Page: Running Benchmarks

# Running Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



The `bench_env` layer provides a high-performance Python-based orchestration framework for evaluating agents on MobileGym tasks. It manages the lifecycle of benchmark episodes, including environment setup, agent interaction, state snapshotting, and scoring.

## CLI Reference: `bench_env.run`

The primary entry point for executing benchmarks is the `python -m bench_env.run` command. This CLI supports extensive configuration for task selection, execution strategy, and agent parameters.

### Task Selection
*   `--task-id`: Run a specific task by its unique identifier (e.g., `alipay-1`).
*   `--suite`: Run a predefined suite of tasks (e.g., `crossapp_commerce`).
*   `--split`: Filter tasks by split (e.g., `train`, `test`, `payment`). These are defined in `bench_env/splits/`.
*   `--list` / `--list-md`: List available tasks matching the filters without executing them.

### Execution Strategy
*   `--parallel`: The number of browser tabs to run in parallel within a single process.
*   `--processes`: The number of OS processes to spawn. Total concurrency = `parallel` * `processes`.
*   `--isolation`: Control storage isolation between runs. Modes include `off`, `tab` (separate localStorage per tab), or `load` (reset state on every page load).
*   `--headless`: Run the browser without a GUI.
*   `--rerun`: Re-run tasks even if results already exist in the output directory.
*   `--resume`: Continue an interrupted run by skipping already completed task IDs.
*   `--prune`: Remove stale trajectory data for tasks that are being re-run.

### Agent & Model Configuration
*   `--agent`: The agent adapter to use (e.g., `autoglm`, `uitars`, `human`).
*   `--model-*`: Pass-through arguments for model configuration (e.g., `--model-name`, `--model-endpoint`, `--model-max-tokens`).
*   `--sample-n`: Number of trajectories to sample per task (used for Pass@k metrics).
*   `--repeat-n`: Number of times to repeat the entire evaluation for variance estimation.
*   `--pass-k`: The $k$ value for Pass@k calculation in the final summary.

## Execution Flow & Runners

MobileGym implements three distinct runner architectures to balance throughput and resource constraints.

### Runner Implementation Logic

```mermaid
graph TD
    subgraph "CLI Entry (bench_env/run.py)"
        START["Parse Args"] --> SELECT["Task Selection (bench_env/splits/)"]
    end

    SELECT -->|"--processes 1 --parallel 1"| SERIAL["SerialRunner"]
    SELECT -->|"--processes 1 --parallel > 1"| PARALLEL["ParallelRunner (Single Process)"]
    SELECT -->|"--processes > 1"| MULTI["MultiProcessRunner"]

    subgraph "Execution Core"
        SERIAL --> EP["Episode Lifecycle"]
        PARALLEL --> EP
        MULTI --> EP
    end

    subgraph "Episode Lifecycle (bench_env/episode.py)"
        EP --> INIT["__SIM__.reset() & Snapshot"]
        INIT --> LOOP["Agent.act() <-> Playwright"]
        LOOP --> FINAL["Final Snapshot & Judge.check_goals()"]
        FINAL --> SAVE["Write results.jsonl"]
    end
```
*Sources: `bench_env/run.py`, `bench_env/episode.py`*

### Runner Types
1.  **SerialRunner**: Executes tasks one by one. Best for debugging and the `human` agent.
2.  **ParallelRunner**: Uses Python `asyncio` to manage multiple Playwright `BrowserContext` instances within a single process. This is memory-efficient but can be CPU-bound if the agent logic is heavy.
3.  **MultiProcessRunner**: Spawns multiple worker processes, each running a `ParallelRunner`. This is the recommended mode for large-scale evaluations (e.g., 416-task test split).

## Output Directory Structure

By default, results are stored in the `/runs` directory, which is ignored by git [`.gitignore:12-12`](). Each run creates a timestamped folder with the following structure:

| File/Folder | Description |
| :--- | :--- |
| `results.jsonl` | Line-delimited JSON containing the raw results for every episode (success, score, tokens, etc.). |
| `summary.json` | Aggregated statistics including Success Rate, Pass@k, and average steps. |
| `trajectory/` | Directory containing detailed step-by-step logs, screenshots, and state diffs for every episode. |
| `args.json` | A record of the CLI arguments used to launch the run. |

## Run Explorer

MobileGym includes a built-in **Run Explorer**, a browser-based viewer for inspecting benchmark results. It is integrated into the Vite development server via the `runsExplorerPlugin`.

*   **Access**: Navigate to `http://localhost:5173/explorer` (or the equivalent port).
*   **Features**: 
    *   Visualizes trajectories with side-by-side screenshots and DOM trees.
    *   Displays agent thoughts vs. actions.
    *   Shows judge critiques and scoring breakdowns.
    *   Filters runs by task ID, success/failure, or agent.

## Scaling & Resource Rules

When running large benchmarks, follow these scaling rules derived from performance testing (documented in `KNOWN_ISSUES.md`):

1.  **Nginx Gateway**: For `--processes > 4`, use the Nginx gateway (`scripts/server/start_nginx_gateway.sh`) instead of `npm run dev`. Nginx handles high-concurrency static file serving and API proxying more reliably than the Vite dev server.
2.  **Memory Overhead**: Each headless browser tab consumes ~200-400MB RAM. Ensure the host machine has sufficient memory for `parallel * processes`.
3.  **Port Collisions**: The `api_gateway.py` Starlette proxy defaults to port 8000. When running multiple independent benchmark sessions on one machine, use the `--port` argument to isolate them.
4.  **Storage Isolation**: Always use `--isolation tab` for parallel runs to ensure that `localStorage` changes in one tab do not leak into another, which would invalidate the judge results.

*Sources: `CONTRIBUTING.md:9-14`(), `bench_env/run.py`*

---

# Page: Task Authoring

# Task Authoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/designing-bench-task/SKILL.md](.claude/skills/designing-bench-task/SKILL.md)
- [.claude/skills/writing-bench-task-judge/SKILL.md](.claude/skills/writing-bench-task-judge/SKILL.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



Task authoring in MobileGym follows a rigorous "design-before-code" workflow to ensure tasks are challenging, verifiable, and free from common pitfalls like initial states already matching goals. This page details the process of creating a benchmark task from conceptual design to Python implementation.

## The Design Workflow

Before writing any Python code, authors must produce two design artifacts to validate the task's feasibility and judgeability. This prevents the creation of tasks that cannot be reliably scored.

### 1. Functional Audit Table
The author must audit the target app's source code to identify what can be manipulated and observed.

| Page/Feature | Source File(s) | User-visible actions | Observable state path |
| :--- | :--- | :--- | :--- |
| Example: Todo List | `pages/TodoList.tsx` | Click "Add", Type task | `apps.notes.todos` |

### 2. Data Sufficiency Check
Authors must confirm that the `defaults.json` or `state.ts` provides at least 3 varied entries for any parameterized field (e.g., if a task asks to delete a contact, there must be at least 3 contacts available to sample from).

### 3. Reliability Audit (The 4 Questions)
For each task, authors must answer:
1. What does the final state/answer look like when the Agent succeeds?
2. What are the 1-2 most common Agent errors? Will the judge correctly fail them (**Soundness**)?
3. Are there alternative paths to completion? Will the judge correctly pass them (**Completeness**)?
4. Are there boundary cases where the ground truth is non-unique or evidence is insufficient?

Sources: [.claude/skills/designing-bench-task/SKILL.md:14-57](), [.claude/skills/writing-bench-task-judge/SKILL.md:10-15]()

---

## Task Hierarchy and Base Classes

MobileGym provides a class hierarchy in `bench_env/task/` to standardize task behavior and evaluation.

### Class Structure Diagram

The following diagram illustrates the relationship between the base classes and the state accessor pattern used in the benchmark environment.

**Task Class & State Accessor Relationship**
```mermaid
classDiagram
    class BaseTask {
        +parameters p
        +expected_changes list
        +_prepare(env_state)
        +_sample(env_state)
        +check_goals(input)
    }
    class CriteriaTask {
        <<abstract>>
        +check_goals(input)
    }
    class AnswerTask {
        <<abstract>>
        +get_answer(input)
    }
    class AppStateAccessor {
        +dict state
        +dict init
        +find_X_by_id(id)
        +check_X_deleted(text)
    }

    BaseTask <|-- CriteriaTask
    BaseTask <|-- AnswerTask
    CriteriaTask o-- AppStateAccessor : uses for judging
    AnswerTask o-- AppStateAccessor : uses for judging
```
Sources: [.claude/skills/writing-bench-task-judge/SKILL.md:19-21](), [.claude/skills/writing-bench-task-judge/SKILL.md:47-86]()

### Core Base Classes
- **`BaseTask`**: The root class defining the lifecycle (`_prepare`, `_sample`) and metadata (difficulty, tags).
- **`CriteriaTask`**: Used for tasks where success is determined by a change in the environment state (e.g., "Set an alarm"). It requires implementing `check_goals()`.
- **`AnswerTask`**: Used for information retrieval tasks (e.g., "What is my next meeting?"). It requires implementing `get_answer()`.

---

## Task Implementation Hooks

Task logic is split into setup (sampling) and evaluation (judging).

### `_prepare(self, env_state)`
This hook is called before the task starts. It is used to modify the environment state to ensure the task is performable (e.g., ensuring an app is installed or a specific setting is toggled).

### `_sample(self, env_state)`
This hook picks the specific parameters for the task instance.
- It must sample from the `env_state` to ensure the target data exists.
- It should `raise ValueError` if no valid candidates exist, which routes to a sampler error rather than a task failure.

### `app.py` State Accessor Pattern
Every app suite includes an `app.py` file containing a class (e.g., `class Notes(AppStateAccessor)`) that wraps the raw JSON state.
- **Find/Lookup**: Methods like `find_contact_by_name` resolve identities.
- **Diff Primitives**: Methods like `removed_item_ids()` help judge deletions.
- **Check Methods**: High-level methods like `check_todo_completed()` should be implemented here and called by the task's `check_goals`.

Sources: [.claude/skills/writing-bench-task-judge/SKILL.md:47-86](), [.claude/skills/writing-bench-task-judge/SKILL.md:104-111]()

---

## The CRUD Judging Model

MobileGym enforces a strict CRUD (Create, Read, Update, Delete) model for judging to ensure reliability.

| Operation | Strategy | Implementation Rule |
| :--- | :--- | :--- |
| **Create** | **Diff** | Compare `init` vs `current` state; check for new items. |
| **Delete** | **Diff** | Verify the target ID exists in `init` but is absent in `current`. |
| **Modify** | **Lookup** | Use `init` to resolve the object ID, then check that ID in `current`. |
| **Query** | **Read** | Read the ground truth from `init` and compare against `input.answer`. |

### State Data Flow Diagram

This diagram shows how `init_state` (before agent action) and `current_state` (after agent action) are used to determine success.

**Judge Data Flow**
```mermaid
graph TD
    subgraph "Environment State"
        S_INIT["input.apps_init (Initial State)"]
        S_CURR["input.apps (Final State)"]
    end

    subgraph "Task Logic"
        SAMPLER["_sample()"]
        PARAMS["self.p (Parameters)"]
        JUDGE["check_goals() / get_answer()"]
    end

    S_INIT --> SAMPLER
    SAMPLER --> PARAMS
    PARAMS --> JUDGE
    S_INIT --> JUDGE
    S_CURR --> JUDGE
    
    JUDGE --> RESULT["JudgeResult (passed: bool)"]
```
Sources: [.claude/skills/writing-bench-task-judge/SKILL.md:23-35](), [.claude/skills/writing-bench-task-judge/SKILL.md:88-102]()

---

## Metadata and Difficulty Bands

Every task must define metadata to facilitate curriculum learning and evaluation filtering.

- **Difficulty Bands (L1-L4)**:
    - **L1**: Single-step, single-app (e.g., "Open Settings").
    - **L2**: Multi-step, single-app (e.g., "Add a new contact").
    - **L3**: Cross-app workflows or complex logic (e.g., "Copy a code from SMS to Alipay").
    - **L4**: Long-horizon, ambiguous, or open-ended tasks.
- **`expected_changes`**: A list of state paths (e.g., `apps.notes.todos`) that the task is allowed to modify. This acts as a "side-effect fence" during judging.
- **Capability Tags**: Metadata such as `content_consumption`, `social_interaction`, or `system_control`.

Sources: [.claude/skills/designing-bench-task/SKILL.md:3-12](), [CONTRIBUTING.md:12-12]()

---

# Page: Judge System

# Judge System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/designing-bench-task/SKILL.md](.claude/skills/designing-bench-task/SKILL.md)
- [.claude/skills/testing-bench-task/SKILL.md](.claude/skills/testing-bench-task/SKILL.md)
- [.claude/skills/writing-bench-task-judge/SKILL.md](.claude/skills/writing-bench-task-judge/SKILL.md)

</details>



The Judge System is the evaluation core of MobileGym, responsible for determining whether an agent successfully completed a task. It operates by comparing the initial environment state, the final environment state, and the agent's provided answer.

## Overview and Data Flow

Evaluation in MobileGym is deterministic and side-effect-free. It uses a "snapshot diffing" approach where the state of all applications and the OS is captured before the task begins (`init`) and after the agent finishes (`current`).

### Key Data Structures

The judge logic primarily interacts with two structures defined in `bench_env/task/schema.py`:

*   **`JudgeInput`**: Contains the state snapshots.
    *   `apps` / `apps_init`: Maps of app names to their respective `Zustand` store states [bench_env/task/schema.py:11-15]().
    *   `os` / `os_init`: Snapshots of the simulated Android OS state (contacts, settings, etc.) [bench_env/task/schema.py:16-17]().
    *   `answer`: The natural language string provided by the agent via the `ANSWER` action [bench_env/task/schema.py:18-18]().
*   **`JudgeResult`**: The output of the evaluation.
    *   `success`: Boolean indicating if all goals were met [bench_env/task/schema.py:25-25]().
    *   `clean`: Boolean indicating if the agent avoided forbidden side effects [bench_env/task/schema.py:26-26]().
    *   `progress`: A float (0.0 to 1.0) representing the completion ratio [bench_env/task/schema.py:27-27]().
    *   `issues`: A list of dictionaries describing which specific sub-goals failed [bench_env/task/schema.py:28-28]().

### The `check_goals()` Contract

Every task must implement `check_goals(self, input: JudgeInput) -> List[Dict]`. This method returns a list of "goal objects" where each object contains:
*   `field`: The name of the checked attribute.
*   `expected`: The ground truth value.
*   `actual`: The value produced by the agent.
*   `passed`: Boolean result of the comparison.

**Sources:** `bench_env/task/schema.py:10-40`, `bench_env/task/base.py:115-125`.

---

## CRUD Strategy Patterns

To ensure **soundness** (no false positives) and **completeness** (no false negatives), judges must follow specific strategy patterns based on the task type.

| Operation | Strategy | Implementation Detail |
| :--- | :--- | :--- |
| **Create** (增) | **Diff** | Compare `init` vs `current`. Identify new IDs and verify their content matches parameters [bench_env/docs/task/TASK_AUTHORING_GUIDE.md:200-210](). |
| **Delete** (删) | **Diff** | Verify the target ID present in `init` is absent in `current` [bench_env/docs/task/TASK_AUTHORING_GUIDE.md:215-220](). |
| **Modify** (改) | **Lookup** | Use `init` to resolve the stable ID of the target, then look up that ID in `current` to check the new value [bench_env/docs/task/TASK_AUTHORING_GUIDE.md:225-235](). |
| **Query** (查) | **Init-Read** | Read the ground truth from `init` and compare it against the agent's `input.answer` string [bench_env/docs/task/TASK_AUTHORING_GUIDE.md:240-250](). |

### Side-Effect Fence (`expected_changes`)

To ensure "clean" execution, tasks define an `expected_changes` list. The system automatically checks if any state paths outside this list were modified. If an agent deletes a contact while the task was only to send an SMS, `clean` will be `False` [bench_env/task/base.py:140-155]().

**Sources:** `.claude/skills/writing-bench-task-judge/SKILL.md:23-35`, `bench_env/docs/task/TASK_AUTHORING_GUIDE.md:200-260`.

---

## Evaluation Logic Entities

The following diagram maps the conceptual judge process to the specific Python classes and methods in the codebase.

### Logic Flow: From Snapshot to Result

```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["Task Goal: 'Send 'Hello' to Alice'"]
    end

    subgraph "Code Entity Space (bench_env/task/)"
        BaseTask["BaseTask (base.py)"]
        AppHelper["App Wrapper (e.g., WeChat in apps.py)"]
        Matcher["match_value (matchers.py)"]
    end

    Task --> BaseTask
    BaseTask -- "calls" --> AppHelper
    AppHelper -- "reads" --> InitState["input.apps_init['wechat']"]
    AppHelper -- "reads" --> CurrState["input.apps['wechat']"]
    
    BaseTask -- "evaluates answer" --> Matcher
    Matcher -- "fuzzy match" --> AgentAnswer["input.answer"]
    
    AppHelper -- "returns goal dict" --> Result["JudgeResult"]
```
**Sources:** `bench_env/task/base.py:100-160`, `bench_env/task/matchers.py:1-50`, `.claude/skills/writing-bench-task-judge/SKILL.md:47-56`.

---

## Fuzzy Matchers

MobileGym provides specialized matchers in `bench_env/task/matchers.py` to handle the variability of LLM responses.

*   **`match_value(expected, actual)`**: The primary matcher. It handles:
    *   **Numeric Extraction**: Extracts numbers from strings (e.g., "The price is 20" matches `20`) [bench_env/task/matchers.py:15-25]().
    *   **Chinese Numbers**: Converts "二十" to `20` [bench_env/task/matchers.py:30-35]().
    *   **Substring Check**: Checks if the expected string exists within the agent's natural language response.
*   **`match_time(expected, actual)`**: Handles various time formats (13:00, 1:00 PM, 下午1点) by normalizing them to a standard 24h string before comparison [bench_env/task/matchers.py:60-80]().
*   **`match_duration(expected, actual)`**: Normalizes durations (e.g., "70 minutes" vs "1 hour 10 mins") to total seconds for comparison [bench_env/task/matchers.py:85-100]().

**Sources:** `bench_env/task/matchers.py:10-110`, `.claude/skills/testing-bench-task/SKILL.md:84-95`.

---

## Grounded Evaluation Mode

For complex queries where extracting a single value is difficult, MobileGym uses "Grounded Evaluation." This involves the agent filling out a hidden **AnswerSheet** app.

### Grounded Check Pipeline

```mermaid
graph LR
    subgraph "Simulator UI"
        AS["AnswerSheet App"]
    end

    subgraph "Task Definition"
        AF["answer_fields: List[str]"]
        BGC["build_grounded_checks()"]
    end

    subgraph "Evaluation"
        Store["AnswerSheet Store"]
        Result["Goal List"]
    end

    AF --> AS
    AS -- "Agent Types" --> Store
    Store --> BGC
    BGC --> Result
```

1.  **`answer_fields`**: Defines the keys the agent sees in the AnswerSheet (e.g., `["Departure Time", "Price"]`) [bench_env/task/base.py:200-210]().
2.  **`AnswerSheet` App**: A system app (`system/AnswerSheet/`) that renders a form for the agent [system/AnswerSheet/AnswerSheetApp.tsx:10-50]().
3.  **`build_grounded_checks()`**: A task method that reads the values from the AnswerSheet store and compares them to ground truth using standard matchers [bench_env/task/base.py:215-225]().

**Sources:** `bench_env/docs/task/GROUNDED_MODE.md:1-50`, `system/AnswerSheet/AnswerSheetApp.tsx:1-100`.

---

# Page: Task Testing

# Task Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/testing-bench-task/SKILL.md](.claude/skills/testing-bench-task/SKILL.md)
- [.claude/skills/writing-bench-task-judge/SKILL.md](.claude/skills/writing-bench-task-judge/SKILL.md)

</details>



The reliability of the MobileGym benchmark depends on the rigor of its offline judge tests. A task is only as good as its ability to distinguish a successful completion from a realistic failure. This page documents the methodology for writing offline tests, the mandatory coverage matrix, and the failure taxonomy used to ensure judges are robust against agent errors.

## Overview of Offline Testing

Offline tests are defined within each task suite's test file (e.g., `bench_env/tests/<suite>/test_tasks.py`). These tests verify that the `check_goals()` and `get_answer()` methods correctly evaluate state transitions and agent responses without requiring a live simulator run.

The testing framework relies on the `make_judge_input` helper to simulate the `JudgeInput` object that a task receives during evaluation [bench_env/tests/conftest.py:1-20]().

### Data Flow for Offline Judging

```mermaid
graph TD
    subgraph "Test Data (test_tasks.py)"
        P["OFFLINE_JUDGE_POSITIVE_CASES"]
        N["OFFLINE_JUDGE_NEGATIVE_CASES"]
        H["HYBRID_EXTRA_NEGATIVE_CASES"]
    end

    subgraph "Input Construction"
        M["make_judge_input / _make_input"]
    end

    subgraph "Task Under Test (task.py)"
        CG["check_goals(input)"]
        GA["get_answer(input)"]
    end

    subgraph "Validation"
        V["pytest (matrix-complete invariant)"]
    end

    P --> M
    N --> M
    H --> M
    M --> CG
    M --> GA
    CG --> V
    GA --> V
```
Sources: [.claude/skills/testing-bench-task/SKILL.md:6-12](), [bench_env/tests/conftest.py:1-20]()

---

## Rule 1: The Matrix-Complete Invariant

To ensure every task is tested, the system enforces a **1:1 matrix-complete coverage rule**.

*   **`test_*_judge_matrix_complete`**: This invariant requires exactly one main positive case and one main negative case for every task defined in the suite [.claude/skills/testing-bench-task/SKILL.md:97-100]().
*   **Positives**: Must use natural language answers for `AnswerTask` to avoid tautological passes [.claude/skills/testing-bench-task/SKILL.md:14-24]().
*   **Negatives**: Must exercise a failure mode from the taxonomy, not just a "mirror" of the positive case [.claude/skills/testing-bench-task/SKILL.md:105-106]().

If a task requires multiple negative variations (e.g., a hybrid task failing on state but passing on answer), the additional cases must be placed in `HYBRID_EXTRA_NEGATIVE_CASES` with suffixed names (e.g., `"TaskName_bad_answer"`) to avoid breaking the 1:1 invariant [.claude/skills/testing-bench-task/SKILL.md:97-100]().

---

## Failure Taxonomy

Tests must pick negative patterns that an agent might realistically produce. Blanket "wrong answer" strings are insufficient.

### Query Task Patterns (查)
| Pattern | Description | Example |
| :--- | :--- | :--- |
| **查错对象** | Correct value for the wrong entity | Task asks for Beijing temp; agent gives Shanghai's temp. |
| **值接近但不对** | Numerical proximity error | Ground truth is 32; agent answers "33". |
| **同义但语义不同** | Contextual mismatch | GT is "Cloudy"; agent answers "Overcast". |
| **多数字干扰** | Noise in response | GT humidity is 40; agent answers "Temp 32, Wind 3" (no 40). |
| **布尔翻转** | Negation subset error | GT is "Success"; agent answers "Did not pass verification". |

### Operate Task Patterns (增/删/改)
| Pattern | Description | Example |
| :--- | :--- | :--- |
| **未操作** | No state change | `curr_state == init_state`. |
| **做反操作** | Inverse of target | Task: "Close the door"; Agent: "Open the door". |
| **操作错误目标** | Target confusion | Task: "Change temp unit"; Agent: "Changes wind unit". |
| **部分完成** | Incomplete sequence | 3-step task; agent only commits the first step. |

Sources: [.claude/skills/testing-bench-task/SKILL.md:28-60]()

---

## Hybrid Task Testing

Hybrid tasks (checking both state and answer) have independent failure axes. They require **at least two negative cases** to ensure the judge doesn't allow one axis to mask the other [.claude/skills/testing-bench-task/SKILL.md:62-71]().

| State | Answer | Expected Result | Coverage Purpose |
| :--- | :--- | :--- | :--- |
| Correct | Correct | **PASS** | Baseline positive |
| Correct | **Wrong** | **FAIL** | Answer validation is independent |
| **Wrong** | Correct | **FAIL** | State validation is independent |

Sources: [.claude/skills/testing-bench-task/SKILL.md:62-71]()

---

## Parametrized Positives for Structured Values

For tasks involving time, duration, or dates, `match_value` substring matching often fails on valid variations (e.g., "13:10" vs "1:10 PM"). If the judge uses `match_time` or `match_duration`, the test must use `@pytest.mark.parametrize` to cover these formats [.claude/skills/testing-bench-task/SKILL.md:84-95]().

```python
# Example of parametrized positives for a train schedule task
@pytest.mark.parametrize("answer", [
    "G7010, 1小时10分, 13:10",         # Exact match
    "G7010, 70分钟, 下午1点10分",       # Chinese natural language
    "G7010, 1小时10分钟, 13:10到达",    # Mixed format
], ids=["exact", "chinese_natural", "mixed"])
async def test_train_time_flexible(self, env, answer):
    # Test logic...
```
Sources: [.claude/skills/testing-bench-task/SKILL.md:88-95]()

---

## Implementation Helpers

### make_judge_input
Defined in `conftest.py`, this helper is the primary way to construct the `input` argument for `check_goals`. It takes the initial state, the final state, and the agent's answer string [bench_env/tests/conftest.py:1-20]().

### Suite-Level Boundary Cases
Every suite should sample at least one instance of the following boundary cases in its extra cases list [.claude/skills/testing-bench-task/SKILL.md:72-83]():
*   **中文数字**: Answers using "二十" instead of "20".
*   **空 answer**: `answer=None` or `answer=""`.
*   **尾零格式**: Currency or decimals like "278.20" vs "278.2".
*   **子串包含陷阱**: Ensuring "Pass" is not falsely triggered by "Did not Pass".

### Mapping NL Space to Code Space

```mermaid
classDiagram
    class OFFLINE_JUDGE_POSITIVE_CASES {
        <<Variable>>
        "Natural Language Answer"
        "Expected State Change"
    }
    class OFFLINE_JUDGE_NEGATIVE_CASES {
        <<Variable>>
        "Failure Taxonomy Pattern"
        "Incorrect State/Answer"
    }
    class JudgeInput {
        +dict apps
        +dict apps_init
        +dict os
        +dict os_init
        +str answer
    }
    class Task {
        +check_goals(JudgeInput)
        +get_answer(JudgeInput)
    }

    OFFLINE_JUDGE_POSITIVE_CASES ..> JudgeInput : "via make_judge_input"
    OFFLINE_JUDGE_NEGATIVE_CASES ..> JudgeInput : "via make_judge_input"
    JudgeInput --> Task : "Evaluated by"
```
Sources: [.claude/skills/testing-bench-task/SKILL.md:6-24](), [bench_env/tests/conftest.py:1-20]()

---

## Checklist for Task Authors

Before submitting a task, ensure the following testing requirements are met [.claude/skills/testing-bench-task/SKILL.md:112-122]():

1.  [ ] **Natural Language**: Positive cases use realistic sentences, not bare ground-truth values.
2.  [ ] **Intentional Negatives**: Negative cases use patterns from the taxonomy (e.g., "查错对象").
3.  [ ] **Hybrid Coverage**: Hybrid tasks have separate tests for state failure and answer failure.
4.  [ ] **Matrix Invariant**: `test_*_judge_matrix_complete` passes (exactly 1:1 main cases).
5.  [ ] **Boundary Sampling**: Suite covers Chinese numbers, empty answers, and substring traps.
6.  [ ] **Structure Parametrization**: Time/Duration tasks use parametrized positives.
7.  [ ] **No Defensive Coding**: Tests do not use `.get()` on state dictionaries; let them fail loudly if the schema is broken.

Sources: [.claude/skills/testing-bench-task/SKILL.md:112-122]()

---

# Page: Agent Adapters

# Agent Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



Agent Adapters provide a standardized interface for integrating diverse Large Language Model (LLM) agents into the MobileGym benchmark environment. By abstracting the communication protocols and action spaces, the system allows agents ranging from simple human-in-the-loop interfaces to advanced vision-language models to operate seamlessly within the simulator.

Sources: [CONTRIBUTING.md:13-13]()

## BaseAgent Architecture

All agent implementations must inherit from the `BaseAgent` abstract class. This class defines the lifecycle and communication contract required by the benchmark runner.

### Core Methods
- `build_messages()`: Constructs the prompt history and multi-modal context (images, accessibility trees) to be sent to the model.
- `parse_response()`: Processes the raw string or structured output from the LLM into a format the environment can execute.
- `act()`: The primary entry point called by the runner to obtain the next action based on the current state.
- `reset()`: Clears the agent's internal memory or state at the beginning of a new task episode.

### LLMClient
The `LLMClient` utility provides a unified wrapper for interacting with OpenAI-compatible endpoints. It handles retries, token counting, and formatting for both text-only and multi-modal requests, ensuring that adapters do not need to implement raw HTTP logic.

Sources: [CONTRIBUTING.md:13-13]()

## Unified Action Enum

To ensure compatibility across different models and task types, MobileGym utilizes a unified `Action` enumeration. Adapters must map model-specific outputs to these canonical actions:

| Action | Description | Parameters |
| :--- | :--- | :--- |
| `CLICK` | Simulates a tap on a specific UI element or coordinate. | `element_id` or `(x, y)` |
| `TYPE` | Injects text into the currently focused input field. | `text` |
| `SWIPE` | Performs a directional swipe across the screen. | `start`, `end`, `duration` |
| `DRAG` | Drags an element from one location to another. | `source`, `target` |
| `BACK` | Triggers the system back navigation. | - |
| `HOME` | Returns the simulator to the home screen. | - |
| `ANSWER` | Submits a final text answer for grounded tasks. | `answer_text` |
| `AWAKE` | Keeps the screen active or wakes the device. | - |

## Existing Adapters

The codebase includes several pre-built adapters for popular mobile agents and research models:

- **`autoglm`**: Adapter for the AutoGLM model series.
- **`generic_v2`**: A flexible adapter for standard vision-language models using structured JSON prompting.
- **`gelab`**: Integration for the GELab agent framework.
- **`uitars`**: Optimized for the UI-TARS model, focusing on high-precision coordinate interaction.
- **`venus`**: Adapter for the Venus agent.
- **`gui_owl`**: Support for the GUI-Owl multi-modal agent.
- **`mai_ui`**: Integration for MAI-UI.
- **`human`**: A manual override adapter that allows a human user to provide actions via the CLI or UI, useful for debugging and generating gold trajectories.

Sources: [CONTRIBUTING.md:13-13]()

## Agent Data Flow

The following diagram illustrates how an agent interacts with the `bench_env` and the simulator layer.

**Agent-Environment Interaction Loop**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["Task Objective (NL)"]
        Thought["Agent Reasoning"]
    end

    subgraph "Code Entity Space: bench_env/agent/"
        BaseAgent["BaseAgent (Abstract Class)"]
        LLMClient["LLMClient (API Wrapper)"]
        Adapter["Specific Adapter (e.g., generic_v2)"]
    end

    subgraph "Simulator Layer"
        SIM["__SIM__ (Browser Global)"]
        State["State Snapshot (JSON)"]
        ActionEnum["Action Enum (CLICK, TYPE, etc.)"]
    end

    Task --> Adapter
    Adapter -->|build_messages| LLMClient
    LLMClient -->|API Request| Thought
    Thought -->|API Response| LLMClient
    LLMClient -->|parse_response| Adapter
    Adapter -->|act| ActionEnum
    ActionEnum -->|evaluate| SIM
    SIM -->|getState| State
    State -->|Context| Adapter
```
Sources: [CONTRIBUTING.md:13-13]()

## Agent Registration

For an agent to be recognized by the benchmark runner (via the `--agent` CLI flag), it must be registered in the agent registry.

**Registry Mechanism**
The file `bench_env/agent/__init__.py` serves as the central registry. New adapters must be imported and added to the mapping within this file. This allows the `bench_env.run` script to dynamically instantiate the correct agent class based on user input.

**Implementation Mapping**
```mermaid
graph LR
    subgraph "Registry: bench_env/agent/__init__.py"
        Registry["Agent Registry Map"]
    end

    subgraph "Implementations"
        A[autoglm.py] --> Registry
        B[generic_v2.py] --> Registry
        C[uitars.py] --> Registry
        D[human.py] --> Registry
    end

    CLI["--agent {name}"] --> Registry
    Registry -->|Instantiate| RunningAgent["Active Agent Instance"]
```
Sources: [CONTRIBUTING.md:13-13]()

## Adding a New Agent

To add a new agent adapter, follow these steps:
1. **Create Adapter**: Create a new Python file in `bench_env/agent/` (e.g., `my_agent.py`).
2. **Inherit BaseAgent**: Implement the `BaseAgent` interface, specifically `build_messages`, `parse_response`, and `act`.
3. **Handle Actions**: Ensure the `parse_response` method correctly maps LLM output to the `bench_env` `Action` types.
4. **Register**: Add the new class to the dictionary in `bench_env/agent/__init__.py`.
5. **Configure**: Add any required API keys or model endpoints to the `.env` file (which is excluded from version control).

Sources: [.gitignore:9-9](), [CONTRIBUTING.md:13-13]()

---

# Page: Task Splits & Catalogue

# Task Splits & Catalogue

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page describes the organization of the MobileGym task library, the split system used for benchmarking, and the tooling available for inspecting the task catalogue. MobileGym organizes tasks into specialized suites and provides a robust whitelist-based split mechanism to categorize tasks by difficulty, risk, and domain.

## Task Splits & Whitelists

MobileGym uses a whitelist-based split system to define subsets of tasks for specific evaluation scenarios. These splits are defined as text files containing task IDs in the `bench_env/splits/` directory [[bench_env/splits/]:1-10]().

### Core Splits

| Split Name | File Path | Purpose |
| :--- | :--- | :--- |
| **test** | `bench_env/splits/test.txt` | The canonical **416-task test split** used for primary benchmarking and leaderboard submissions. |
| **train** | `bench_env/splits/train.txt` | A set of tasks designated for agent training or few-shot demonstration mining. |
| **payment** | `bench_env/splits/payment.txt` | Tasks involving financial transactions (e.g., Alipay, eBay) to evaluate reliability in high-stakes environments. |
| **high_risk** | `bench_env/splits/high_risk.txt` | Tasks that could lead to irreversible state changes or privacy leaks (e.g., deleting files, sending SMS). |

### The 416-Task Canonical Split
The `test` split is the standard benchmark for MobileGym. It is curated to ensure broad coverage across all 40+ apps and represents a balanced distribution of difficulty levels (L1 to L4) and capability requirements (e.g., UI navigation, data retrieval, multi-app coordination).

Sources: `bench_env/splits/test.txt`, `bench_env/splits/train.txt`, `bench_env/splits/payment.txt`, `bench_env/splits/high_risk.txt`.

## Task Catalogue Structure

Tasks are organized into suites based on their target application or cross-app domain.

### App-Specific Suites
Every app in `apps/` or `system/` typically has a corresponding task suite. These tasks focus on the internal functionality of that specific app.
*   **System Apps**: `settings`, `contacts`, `calendar`, `clock`, `notes`, `file_manager`, `sms`, `browser`, etc.
*   **Third-Party Apps**: `alipay`, `bilibili`, `ebay`, `map`, `redbook`, `reddit`, `spotify`, `wechat`, etc.

### Cross-App Suites
MobileGym includes specialized suites for tasks that require an agent to navigate and transfer data between multiple applications:

*   **crossapp_commerce**: Tasks involving shopping, payments, and order tracking across apps like eBay and Alipay.
*   **crossapp_content**: Tasks involving media consumption, sharing, and social posting across apps like Spotify, RedBook, and WeChat.
*   **crossapp_life**: Everyday tasks like checking weather, booking tickets (Railway12306), and navigation (Map).
*   **crossapp_work**: Productivity-focused tasks involving Email, Calendar, Notes, and File Manager.

Sources: `bench_env/suites/` (implied structure), `bench_env/task_listing.py`.

## Task Listing & Inspection Tooling

MobileGym provides a dedicated utility, `task_listing.py`, to query and export the task catalogue. This is accessible via the `--list` and `--list-md` commands in the benchmark runner [[bench_env/task_listing.py]:1-50]().

### Listing Commands
Users can list tasks filtered by suite or split to understand the evaluation scope.

```bash
# List all tasks in the canonical test split
python -m bench_env.run --split test --list

# Export the 'crossapp_work' suite to a Markdown table
python -m bench_env.run --suite crossapp_work --list-md
```

### Catalogue Data Flow
The following diagram illustrates how `task_listing.py` aggregates metadata from task definitions to generate the catalogue.

**Task Metadata Aggregation**
```mermaid
graph TD
    subgraph "Task Definitions"
        A["BaseTask"] -- "Inherited by" --> B["AppTask"]
        B -- "Defined in" --> C["apps/suite/task_id.py"]
    end

    subgraph "Metadata Extraction"
        D["task_listing.py"] -- "Scans" --> C
        D -- "Reads" --> E["bench_env/splits/*.txt"]
    end

    subgraph "Output Formats"
        D -- "--list" --> F["Console Table (Rich)"]
        D -- "--list-md" --> G["Markdown Documentation"]
    end

    style A stroke-dasharray: 5 5
```
Sources: `bench_env/task_listing.py:10-45`(), `bench_env/run.py` (CLI entry point).

## Relationship between Splits and Suites

While a **Suite** is a logical grouping by domain or app, a **Split** is a filter applied across suites for experimental control.

**Split vs. Suite Logic**
```mermaid
graph LR
    subgraph "Suites (Domain Groups)"
        S1["Suite: Alipay"]
        S2["Suite: Settings"]
        S3["Suite: CrossApp_Work"]
    end

    subgraph "Splits (Evaluation Filters)"
        SP1["Split: test.txt"]
        SP2["Split: high_risk.txt"]
    end

    S1 --> T1["task_alipay_001"]
    S1 --> T2["task_alipay_002"]
    S2 --> T3["task_settings_001"]
    S3 --> T4["task_work_001"]

    T1 -.-> SP1
    T2 -.-> SP2
    T3 -.-> SP1
    T4 -.-> SP1
    
    note["Task IDs are mapped to Splits via bench_env/splits/"]
```

### Implementation Detail: Whitelist Filtering
The benchmark runner (`bench_env.run`) uses the `TaskSplit` class (or equivalent logic in `task_listing.py`) to intersect the requested `--suite` with the requested `--split`. If a task ID is not present in the specified split file, it is excluded from the run or listing [[bench_env/task_listing.py]:20-35]().

Sources: `bench_env/task_listing.py:20-40`(), `bench_env/splits/test.txt`().

---

# Page: Infrastructure & Tooling

# Infrastructure & Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/sync-main-into-demo.yml](.github/workflows/sync-main-into-demo.yml)
- [.gitignore](.gitignore)
- [.nginx/nginx.source.conf](.nginx/nginx.source.conf)

</details>



This section provides a high-level overview of the MobileGym build pipeline, server infrastructure, and development ecosystem. The project utilizes a modern web stack centered around Vite and TypeScript, supplemented by Python-based gateway services and automated CI/CD workflows for demo deployment.

## Build Pipeline & Vite Tooling

The frontend of MobileGym is managed via **Vite**, targeting **ES2022** with strict TypeScript enforcement. The build pipeline is responsible for more than just transpiling code; it orchestrates a complex set of artifact generators that transform declarative navigation files into optimized JSON graphs used by both the UI and the benchmark agents.

Key responsibilities of the build pipeline include:
*   **App Discovery**: Automatic detection of application modules via `import.meta.glob`.
*   **Artifact Generation**: Building navigation graphs, action task lists, and app state schemas.
*   **Linting & Validation**: Enforcing project-specific rules, such as banning the native `Date` object in favor of `TimeService` and preventing the use of `useNavigate` in favor of the OS-managed `useAppNavigationHandler`.

For details, see [Build Pipeline & Vite Tooling](#5.1).

**Sources:**
*   [.gitignore:38-43]() (Navigation/action graph artifacts)
*   [scripts/build_nav_artifacts.mjs]() (Core artifact generation script)

## Server & Nginx Gateway

While `npm run dev` is used for local frontend development, production-like environments and high-concurrency benchmark workloads utilize a specialized **Nginx Gateway** setup. This infrastructure provides a unified entry point for the frontend, static assets, and the Python-based API gateway.

The server architecture features:
*   **Nginx Proxy**: Handles SSL/TLS termination, static file serving (including `/sdcard/` and `/cdn/` data mirrors), and request routing to the API gateway.
*   **API Gateway**: A **Starlette**-based proxy (`api_gateway.py`) that handles communication between the simulator and backend services.
*   **Performance Tuning**: Configured for high-throughput with 8 worker processes and 2048 connections to support parallel benchmark execution.

For details, see [Server & Nginx Gateway](#5.2).

**Sources:**
*   [.nginx/nginx.source.conf:1-7]() (Worker and connection configuration)
*   [.nginx/nginx.source.conf:61-65]() (API gateway proxy block)
*   [.nginx/nginx.source.conf:75-84]() (CDN and data mirror configuration)

## CI/CD & Demo Deployment

MobileGym uses **GitHub Actions** to maintain a live demo environment. The primary workflow, `sync-main-into-demo`, automates the process of merging updates from the `main` branch into a specialized `demo` branch while ensuring build stability.

The deployment pipeline includes:
*   **Automated Merging**: Safely merges `main` into `demo` and creates/updates Pull Requests via the GitHub CLI.
*   **Build Validation**: Validates the build using demo-specific environment variables (e.g., `VITE_CDN_BASE`, `VITE_AI_BASE_URL`).
*   **Environment Isolation**: Uses concurrency groups to prevent race conditions during deployment.

For details, see [CI/CD & Demo Deployment](#5.3).

**Sources:**
*   [.github/workflows/sync-main-into-demo.yml:1-14]() (Workflow definition and concurrency)
*   [.github/workflows/sync-main-into-demo.yml:57-67]() (Demo build step with environment variables)

## Development Scripts

The `scripts/` directory contains a suite of utility tools designed to automate repetitive tasks and maintain codebase integrity. These range from navigation analyzers to i18n dictionary generators.

Major script categories include:
*   **Navigation Tools**: Analyzers and consistency checkers for the declarative navigation system.
*   **Audit Tools**: Benchmarking and store getter linters to ensure performance and architectural compliance.
*   **System Helpers**: Tools for generating the virtual IME dictionary and exporting app state schemas.

For details, see [Development Scripts](#5.4).

**Sources:**
*   [.gitignore:38-43]() (List of artifacts generated by scripts)
*   [.github/workflows/sync-main-into-demo.yml:65-66]() (Usage of build-demo-site.sh)

### Infrastructure Entity Map

The following diagram illustrates how high-level infrastructure concepts map to specific files and scripts within the codebase.

**Infrastructure to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        BuildPipeline["Build Pipeline"]
        NginxGateway["Nginx Gateway"]
        CICD["CI/CD Pipeline"]
        Artifacts["Generated Artifacts"]
    end

    subgraph "Code Entity Space"
        ViteConfig["vite.config.ts"]
        NginxConf[".nginx/nginx.source.conf"]
        SyncWorkflow[".github/workflows/sync-main-into-demo.yml"]
        BuildNavScript["scripts/build_nav_artifacts.mjs"]
        NavGraph["public/*_nav_graph.json"]
        APIGateway["api_gateway.py"]
    end

    BuildPipeline --> ViteConfig
    BuildPipeline --> BuildNavScript
    BuildNavScript --> NavGraph
    NginxGateway --> NginxConf
    NginxGateway --> APIGateway
    CICD --> SyncWorkflow
```
**Sources:**
*   [.nginx/nginx.source.conf:1-96]()
*   [.github/workflows/sync-main-into-demo.yml:1-97]()
*   [.gitignore:38-43]()

### Server Request Flow

The following diagram traces a request through the infrastructure layers, showing how Nginx routes traffic based on the path.

**Nginx Routing Logic**
```mermaid
graph TD
    Client["Client Request"] --> Nginx["Nginx (Port: __PORT__)"]
    
    Nginx -- "Path: /" --> Dist["dist/index.html"]
    Nginx -- "Path: /api/gw/" --> Starlette["api_gateway.py (Port: __API_PORT__)"]
    Nginx -- "Path: /cdn/" --> DataMirror["mobilegym-data/ (Local Mirror)"]
    Nginx -- "Path: /sdcard/" --> SDCard["public/sdcard/"]
    Nginx -- "Path: /paper/" --> Paper["web/ (Paper Landing Page)"]

    subgraph "Backend Services"
        Starlette
    end
    
    subgraph "Static Storage"
        Dist
        DataMirror
        SDCard
        Paper
    end
```
**Sources:**
*   [.nginx/nginx.source.conf:43-44]() (Root mapping)
*   [.nginx/nginx.source.conf:56-59]() (SDCard mapping)
*   [.nginx/nginx.source.conf:61-65]() (API Gateway mapping)
*   [.nginx/nginx.source.conf:68-72]() (Paper alias)
*   [.nginx/nginx.source.conf:75-84]() (CDN/Data mirror mapping)

---

# Page: Build Pipeline & Vite Tooling

# Build Pipeline & Vite Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [app.css](app.css)

</details>



This page documents the build infrastructure and development tooling of MobileGym. The project utilizes **Vite** for rapid development and bundling, complemented by a suite of custom Node.js and Python scripts that generate the static artifacts (navigation graphs, action tasks, and schema definitions) required for the benchmark environment.

### Project Lifecycle Commands

The project lifecycle is managed via standard npm scripts. The frontend is built as a Single Page Application (SPA) targeting a fixed viewport of 360x800 pixels [app.css:95-98]().

| Command | Purpose | Key Tools |
|:---|:---|:---|
| `npm run dev` | Starts the Vite development server with HMR. | Vite, Tailwind CSS |
| `npm run build` | Bundles the application for production into `dist/`. | Rollup, TypeScript |
| `npm run preview` | Serves the local `dist/` folder for verification. | Vite Preview |
| `npm run lint` | Executes static analysis and style checks. | ESLint, custom lint scripts |
| `npm run test` | Runs unit and integration tests. | Vitest |

### Vite Configuration & Plugins

MobileGym uses a highly customized Vite configuration to handle app discovery and benchmark-specific tooling.

#### App Discovery Mechanism
The OS discovers available applications dynamically using Vite's `import.meta.glob`. This allows the `AppNavigatorRegistry` to register apps without manual imports for every new directory in `apps/` or `system/`.

#### Custom Plugins
1.  **Runs Explorer Plugin**: Integrates the `bench_env` results viewer into the development server, allowing developers to inspect trajectories and state snapshots directly in the browser.
2.  **CDN Mapping**: Maps the `/cdn` prefix to the local `mobilegym-data/` mirror during development [Vite config/env:50-55](). This ensures that large assets like wallpapers and ringtones are accessible without bloating the main repository.

#### Build-Time Artifact Generation
Several scripts are executed (manually or via CI) to generate JSON artifacts that the `bench_env` and OS layer rely on. These artifacts are explicitly ignored by git to prevent merge conflicts [ .gitignore:38-43]().

- **Navigation Graphs**: Generated by `scripts/build_nav_artifacts.mjs`, these files (`*_nav_graph.json`) represent the Finite State Machine (FSM) of an app's navigation declaration [ .gitignore:39]().
- **Action Tasks**: Derived from navigation graphs, these files (`*_action_tasks.json`) map UI states to executable agent actions [ .gitignore:42]().
- **SDCard Manifest**: A JSON index of the simulated file system [ .gitignore:36]().

### TypeScript & Linting Rules

The codebase enforces strict TypeScript configurations (ES2022) and custom ESLint rules to maintain the integrity of the simulation.

#### Key Constraints
- **Strict Typing**: Mandatory for all OS services and state stores.
- **Path Aliases**: Uses `@/*` mapping to the `src/` directory for cleaner imports.
- **Banned APIs**:
    - `new Date()`: Banned in favor of `TimeService` to ensure deterministic time within the simulator [OS Services Overview]().
    - `useNavigate()`: Standard React Router navigation is restricted; apps must use the OS-provided `useAppNavigationHandler` and `AppNavigator` to maintain the "Shadow History" mechanism.
- **Store Getters**: The script `scripts/lint_store_getters.mjs` prevents the use of getters in Zustand actions to ensure state snapshots remain serializable.

### Environment Configuration

MobileGym uses `.env` files for optional external integrations. These variables are prefixed with `VITE_` to be accessible in the browser runtime [ .env.example:2-3]().

| Variable | Description | Impact if Missing |
|:---|:---|:---|
| `VITE_GOOGLE_MAPS_API_KEY` | Live fallback for `apps/Map`. | Uses bundled snapshots/cache [ .env.example:10-13](). |
| `VITE_AI_BASE_URL` | Endpoint for OS-level AI services. | Uses mock/random replies [ .env.example:39-40](). |
| `VITE_CDN_BASE` | Prefix for large static assets. | Defaults to local `/cdn` path [ .env.example:51-52](). |
| `VITE_STORAGE_ISOLATION_MODE` | Controls `localStorage` partitioning. | Defaults to app-defined mode [ .env.example:66-67](). |

### Build Pipeline Data Flow

The following diagram illustrates how source code and declarations are transformed into the runtime artifacts used by the Simulator and the Benchmark Agent.

**Title: Artifact Generation Pipeline**
```mermaid
graph TD
    subgraph "Source Code (src/apps/)"
        A["navigation.declaration.ts"]
        B["state.ts"]
        C["*App.tsx"]
    end

    subgraph "Build Scripts (scripts/)"
        D["build_nav_artifacts.mjs"]
        E["check_navigation_declaration_consistency.mjs"]
        F["lint_store_getters.mjs"]
    end

    subgraph "Generated Artifacts (public/)"
        G["*_nav_graph.json"]
        H["*_action_tasks.json"]
    end

    subgraph "Runtime Consumers"
        I["OS TaskManager"]
        J["bench_env Agent"]
    end

    A --> D
    A --> E
    D --> G
    D --> H
    B --> F
    
    G --> I
    H --> J
    C --> I
```
Sources: [ .gitignore:38-43](), [ .env.example:1-16](), [ app.css:95-104]()

### CSS & Styling Architecture

The project uses **Tailwind CSS** with a mobile-first, fixed-viewport approach.

#### Viewport Constraints
The `#root` element is locked to **360x800** pixels [app.css:96-97](). To fit various screen sizes, a CSS variable `--sim-scale` is used to scale the entire simulator interface [app.css:102]().

#### System-Wide Styles
- **Scrollbars**: Hidden globally to simulate the Android overlay scrollbar behavior [app.css:33-40]().
- **Touch Actions**: Explicitly enabled via `data-scroll-direction` attributes to support Playwright/Pointer events during automated swipes [app.css:87-92]().
- **Keyboard Handling**: Elements marked with `data-hide-on-keyboard` are automatically hidden when the simulated IME is active [app.css:113-115]().

**Title: Styling & Layout Entity Mapping**
```mermaid
graph LR
    subgraph "DOM Attributes"
        ATTR1["data-scroll-container"]
        ATTR2["data-keyboard-active"]
        ATTR3["data-os-clipboard"]
    end

    subgraph "CSS Selectors (app.css)"
        SEL1["[data-scroll-container]"]
        SEL2["[data-keyboard-active]"]
        SEL3["[data-os-clipboard]"]
    end

    subgraph "Logic Entities"
        LE1["Touch Panning Logic"]
        LE2["AdjustResize Layout"]
        LE3["Text Selection Permissions"]
    end

    ATTR1 --- SEL1
    ATTR2 --- SEL2
    ATTR3 --- SEL3

    SEL1 --- LE1
    SEL2 --- LE2
    SEL3 --- LE3
```
Sources: [ app.css:47-50](), [ app.css:87-92](), [ app.css:113-115]()

### i18n & Assets
- **i18n**: Managed via static resource files in `apps/**/res/strings.ts`.
- **Assets**: App-specific icons and images are stored in `res/` directories, but excluded from Tailwind scans if they contain no classes to optimize build performance [app.css:6-12]().
- **IME Dictionary**: A generated JSON dictionary used by the `KeyboardService` to provide candidate suggestions during `TYPE` actions.

Sources: [ .gitignore:35-43](), [ app.css:1-27](), [ .env.example:50-55]()

---

# Page: Server & Nginx Gateway

# Server & Nginx Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [.nginx/nginx.source.conf](.nginx/nginx.source.conf)

</details>



The MobileGym infrastructure utilizes a high-performance Nginx gateway to serve the simulator frontend, static assets, and proxy API requests. While `npm run dev` is suitable for single-user development, the Nginx gateway is the preferred production-grade server for parallel benchmark workloads, providing SSL/TLS termination, HTTP/2 support, and optimized static file delivery.

### Overview & Data Flow

The gateway architecture consists of three primary components:
1.  **Nginx Server**: Acts as the entry point, handling SSL, static assets (`/assets/`, `/cdn/`, `/sdcard/`), and routing.
2.  **API Gateway Proxy**: A Starlette-based Python service that handles cross-origin requests and local API calls.
3.  **Static Files**: The compiled React application (in `dist/`) and external large media files (in `mobilegym-data/`).

#### Request Routing Diagram

```mermaid
graph TD
    User["User / Playwright Agent"] -- "HTTPS (Port __PORT__)" --> Nginx["Nginx Gateway"]
    
    subgraph "Nginx Location Blocks"
        L_Root["/ (Root)"] --> Dist["dist/index.html"]
        L_Assets["/assets/"] --> DistAssets["dist/assets/ (Immutable)"]
        L_CDN["/cdn/"] --> MGData["mobilegym-data/ (Large Media)"]
        L_SDCard["/sdcard/"] --> SDData["dist/sdcard/"]
        L_Paper["/paper/"] --> PaperRepo["web/ (Paper Landing)"]
        L_API["/api/gw/"] --> APIGW["API Gateway (Port __API_PORT__)"]
    end

    APIGW -- "Fetch/Proxy" --> Internet["External APIs (QWeather/AMap)"]
```
Sources: [.nginx/nginx.source.conf:33-94](), [.env.example:49-55]()

---

### Nginx Configuration Template

The gateway is configured via a template file located at `.nginx/nginx.source.conf`. During the startup process, a script replaces specific placeholders with environment-specific values to generate the final runtime configuration.

#### Key Placeholders
| Placeholder | Description |
| :--- | :--- |
| `__ROOT__` | The absolute path to the repository root. |
| `__PORT__` | The HTTPS port the gateway listens on (default 443 or custom). |
| `__API_PORT__` | The local port where the `api_gateway.py` service is running. |
| `__NGINX_DIR__` | The runtime directory for logs and PIDs (usually `.nginx/`). |
| `__MIME_TYPES__` | Path to the system `mime.types` file. |

#### Performance Tuning
The configuration is optimized for high-concurrency benchmark environments:
*   **Worker Processes**: Set to `8` to utilize multi-core systems [.nginx/nginx.source.conf:1]().
*   **Connections**: Supports `2048` worker connections [.nginx/nginx.source.conf:6]().
*   **Keepalive**: Optimized with `keepalive_timeout 300` and `keepalive_requests 100000` to reduce TCP handshake overhead during rapid agent interactions [.nginx/nginx.source.conf:15-16]().
*   **Compression**: `gzip` is enabled for text, JSON, and JavaScript types [.nginx/nginx.source.conf:17-18]().
*   **SSL**: Supports TLS v1.2 and v1.3 with a 10m shared session cache [.nginx/nginx.source.conf:39-41]().

Sources: [.nginx/nginx.source.conf:1-41]()

---

### Location Blocks & Static Assets

Nginx manages different categories of content with specific caching and aliasing rules:

| Path | Mapping | Cache Policy |
| :--- | :--- | :--- |
| `/` | `dist/` | `try_files` to `index.html` for SPA routing. |
| `/assets/` | `dist/assets/` | `public, immutable` (1 year) [.nginx/nginx.source.conf:46-49](). |
| `/cdn/` | `mobilegym-data/` | `public, immutable` (30 days); `access_log off` to save I/O [.nginx/nginx.source.conf:75-84](). |
| `/sdcard/` | `dist/sdcard/` | `public` (1 hour) [.nginx/nginx.source.conf:56-59](). |
| `/paper/` | `web/` | `no-cache` (Alias to local repo for instant updates) [.nginx/nginx.source.conf:68-72](). |

#### The `/cdn/` Alias
The `/cdn/` block is critical for MobileGym. It maps to the `mobilegym-data/` directory, which is excluded from Git. This directory contains high-volume static data such as app icons, wallpapers, and ringtones. If this directory is missing, these media files will return 404, though the core simulator remains functional [.env.example:49-55](), [.nginx/nginx.source.conf:75-84]().

Sources: [.nginx/nginx.source.conf:43-94](), [.env.example:49-55]()

---

### API Gateway (`api_gateway.py`)

The API Gateway is a Starlette-based proxy that handles requests directed to `/api/gw/`. It serves two main purposes:
1.  **CORS Bypass**: Allows the frontend to request data from external providers (like QWeather or AMap) without encountering Cross-Origin Resource Sharing restrictions.
2.  **Security**: Filters requests based on the `VITE_GW_ALLOW_HOSTS` allowlist defined in `.env` [.env.example:58-63]().

The Nginx configuration proxies these requests using `proxy_pass http://127.0.0.1:__API_PORT__;` with a 60s read timeout to accommodate slow LLM or API responses [.nginx/nginx.source.conf:61-65]().

Sources: [.nginx/nginx.source.conf:61-65](), [.env.example:57-63]()

---

### Execution & Lifecycle

#### `start_nginx_gateway.sh`
This script orchestrates the server startup:
1.  Generates the runtime configuration from `.nginx/nginx.source.conf`.
2.  Creates required directories in `.nginx/temp/` for client bodies and proxy buffers [.nginx/nginx.source.conf:27-31]().
3.  Generates self-signed SSL certificates for `localhost` if they do not exist.
4.  Starts the `api_gateway.py` process and records its PID in `.api_gateway.pid` [.gitignore:54]().
5.  Launches Nginx using the generated config.

#### When to use Nginx vs `npm run dev`
*   **Use `npm run dev`**: For UI development, app styling, and debugging single tasks. It provides Hot Module Replacement (HMR).
*   **Use Nginx Gateway**: For running `bench_env` benchmarks, especially with `--parallel` or `--processes` flags. Nginx handles the high-frequency asset requests from multiple Playwright instances much more efficiently than the Vite development server.

### Code Entity Mapping

The following diagram maps the logical server components to the physical files and configuration keys used in the codebase.

```mermaid
classDiagram
    class NginxTemplate {
        +file: .nginx/nginx.source.conf
        +worker_processes: 8
        +keepalive_timeout: 300
    }
    class EnvironmentVariables {
        +VITE_CDN_BASE
        +VITE_GW_ALLOW_HOSTS
    }
    class ServerScripts {
        +start_nginx_gateway.sh
        +api_gateway.py
    }
    class RuntimeFiles {
        +.nginx/nginx.pid
        +.api_gateway.pid
        +.nginx/logs/access.log
    }

    NginxTemplate ..> RuntimeFiles : generates
    EnvironmentVariables ..> NginxTemplate : configures
    ServerScripts ..> RuntimeFiles : manages
```
Sources: [.nginx/nginx.source.conf:1-3](), [.env.example:55-63](), [.gitignore:50-54]()

---

# Page: CI/CD & Demo Deployment

# CI/CD & Demo Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/sync-main-into-demo.yml](.github/workflows/sync-main-into-demo.yml)

</details>



The MobileGym project utilizes automated workflows to maintain a stable public-facing demonstration site while development continues on the `main` branch. This automation ensures that the `demo` branch—which powers the live site—is synchronized with the latest validated changes from `main` without introducing breaking changes or build regressions.

## Automated Sync Workflow

The primary mechanism for deployment is the `sync-main-into-demo` GitHub Actions workflow. This workflow automates the merging of the development branch into the production-ready demo branch.

### Workflow Triggers and Concurrency
The workflow is designed to trigger automatically upon any push to the `main` branch [[.github/workflows/sync-main-into-demo.yml:4-5]](). It can also be manually triggered via `workflow_dispatch` [[.github/workflows/sync-main-into-demo.yml:6]]().

To prevent race conditions and redundant builds, a concurrency group is defined. If a new push occurs while a previous sync is still running, the existing job is cancelled in favor of the newer one [[.github/workflows/sync-main-into-demo.yml:12-14]]().

### Sync Branch Strategy
The workflow does not push directly to the `demo` branch. Instead, it uses an intermediate `sync-main-into-demo` branch to validate the merge and build [[.github/workflows/sync-main-into-demo.yml:35]]().

1.  **Fetch & Checkout**: The runner fetches the `main`, `demo`, and `sync-main-into-demo` branches [[.github/workflows/sync-main-into-demo.yml:33-34]]().
2.  **Merge**: It performs a non-fast-forward merge (`--no-ff`) of `origin/main` into the sync branch [[.github/workflows/sync-main-into-demo.yml:38]]().
3.  **Conflict Handling**: If a merge conflict occurs at this stage, the job fails immediately, ensuring the `demo` branch remains untouched and stable [[.github/workflows/sync-main-into-demo.yml:37]]().
4.  **Change Detection**: The workflow checks for actual differences between the current `demo` and the new merge. If no changes are detected, subsequent build and PR steps are skipped [[.github/workflows/sync-main-into-demo.yml:40-44]]().

### Build Validation
Before the changes are considered for the `demo` branch, a full production build is executed. This serves as a "smoke test" to ensure that the code in `main` is compatible with the demo environment configurations.

The build process uses specific environment variables tailored for the public demo:
*   `VITE_CDN_BASE`: Points to the dedicated CDN for assets [[.github/workflows/sync-main-into-demo.yml:60]]().
*   `VITE_AI_BASE_URL` & `VITE_AI_MODEL`: Configures the default AI agent behavior for the web-based simulator [[.github/workflows/sync-main-into-demo.yml:61-62]]().
*   `VITE_GOOGLE_MAPS_API_KEY`: Injected via GitHub Secrets for map-based tasks [[.github/workflows/sync-main-into-demo.yml:63]]().

The build is performed by the `scripts/build-demo-site.sh` script [[.github/workflows/sync-main-into-demo.yml:66]]().

### PR Management via gh CLI
Once the build succeeds, the workflow pushes the validated `sync-main-into-demo` branch to the remote [[.github/workflows/sync-main-into-demo.yml:70]](). It then uses the GitHub CLI (`gh`) to manage a Pull Request:

*   **Update**: If an open PR already exists from `sync-main-into-demo` to `demo`, it updates the PR description [[.github/workflows/sync-main-into-demo.yml:86-89]]().
*   **Create**: If no such PR exists, it creates a new one [[.github/workflows/sync-main-into-demo.yml:91-96]]().

This human-in-the-loop step allows maintainers to do a final check before the live site is updated.

## Logic and Data Flow

The following diagram illustrates the flow from a code push on `main` to the generation of a deployment Pull Request.

**Workflow: Main to Demo Synchronization**
```mermaid
graph TD
    push["push to main"] --> checkout["Checkout & Fetch origin/main, origin/demo"]
    checkout --> merge["git merge --no-ff origin/main"]
    merge -- "Conflict" --> fail["Job Fails (Demo Safe)"]
    merge -- "Success" --> diff{"Any Changes?"}
    diff -- "No" --> exit["Exit Gracefully"]
    diff -- "Yes" --> build["npm ci && scripts/build-demo-site.sh"]
    build -- "Build Error" --> fail
    build -- "Build Success" --> push_sync["git push origin sync-main-into-demo"]
    push_sync --> gh_check{"Existing PR?"}
    gh_check -- "Yes" --> gh_edit["gh pr edit"]
    gh_check -- "No" --> gh_create["gh pr create"]
```
**Sources:** [[.github/workflows/sync-main-into-demo.yml:1-97]]()

## Infrastructure Entity Mapping

This diagram maps the CI/CD conceptual steps to the specific files and commands executed within the GitHub Actions environment.

**Entity Mapping: CI/CD Pipeline**
```mermaid
graph LR
    subgraph "GitHub Actions Runner"
        A[".github/workflows/sync-main-into-demo.yml"] -- "executes" --> B["git merge"]
        A -- "sets env" --> C["VITE_CDN_BASE"]
        A -- "triggers" --> D["scripts/build-demo-site.sh"]
        A -- "calls" --> E["gh CLI"]
    end

    subgraph "Git Repository"
        B -- "creates" --> F["branch: sync-main-into-demo"]
        F -- "target" --> G["branch: demo"]
    end

    subgraph "Deployment"
        E -- "manages" --> H["Pull Request"]
        D -- "produces" --> I["dist/"]
    end
```
**Sources:** [[.github/workflows/sync-main-into-demo.yml:1-97]]()

## Key Implementation Details

| Feature | Implementation |
| :--- | :--- |
| **Concurrency Control** | `cancel-in-progress: true` ensures only the latest commit is processed [[.github/workflows/sync-main-into-demo.yml:14]](). |
| **Environment Variables** | Prefixed with `VITE_` to be accessible in the client-side code during the Vite build [[.github/workflows/sync-main-into-demo.yml:60-63]](). |
| **Security** | Uses `secrets.VITE_GOOGLE_MAPS_API_KEY` to prevent leaking sensitive keys in the repository [[.github/workflows/sync-main-into-demo.yml:63]](). |
| **State Detection** | Uses `git diff --quiet origin/demo...HEAD` to determine if a PR is necessary [[.github/workflows/sync-main-into-demo.yml:40]](). |
| **PR Automation** | Uses `gh pr list` with `--jq` filters to detect existing PRs and avoid duplicates [[.github/workflows/sync-main-into-demo.yml:79-84]](). |

**Sources:** [[.github/workflows/sync-main-into-demo.yml:1-97]]()

---

# Page: Development Scripts

# Development Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)

</details>



This page provides a technical reference for the utility scripts located in the `scripts/` directory and related subdirectories. These scripts facilitate navigation graph generation, consistency checking, linting, and environment preparation for the MobileGym simulator and benchmark.

## 1. Navigation Artifact Pipeline

The navigation system relies on a declarative Finite State Machine (FSM) defined in `navigation.declaration.ts` for each app. A set of scripts processes these declarations into JSON artifacts used for trajectory synthesis, task generation, and automated pathfinding.

### 1.1 build_nav_artifacts.mjs
This is the primary entry point for generating app-specific navigation artifacts. It orchestrates the analysis of the navigation declaration and the generation of action tasks.

**Implementation Details:**
- **Entry Point:** [scripts/build_nav_artifacts.mjs:1-125]()
- **Data Flow:** 
  1. Invokes `navigation_declaration_analyzer.mjs` to parse the app's `navigation.declaration.ts`.
  2. Generates `*_nav_graph.json` (the raw FSM) and `*_nav_graph_simplified.json`.
  3. If `--data` is provided, it generates a `*_data_graph.json` by exploring state transitions with sample data.
  4. Invokes `generate_action_tasks_from_nav_graph.mjs` to produce `*_action_tasks.json`.

**Key Arguments:**
- `<AppName>`: The directory name of the app (e.g., `Alipay`).
- `--data <path>`: Path to the data index for data-aware graph generation [scripts/build_nav_artifacts.mjs:31-31]().
- `--skip-tasks`: Updates graphs but skips action task generation [scripts/build_nav_artifacts.mjs:34-34]().

### 1.2 navigation_declaration_analyzer.mjs
This script performs static and dynamic analysis on the navigation declaration. It resolves routes, UI states, and transitions into a graph structure.

**Implementation Details:**
- **Key Functions:** `analyzeNavigationDeclaration(appId)`
- **Logic:** It imports the `navigation.declaration.ts` file and iterates through the `routes` and `uiStates` to build a directed graph where nodes are states and edges are actions/transitions.

### 1.3 check_navigation_declaration_consistency.mjs
A validation tool used to ensure the declaration is logically sound and matches the actual implementation.

**Implementation Details:**
- **Checks performed:**
  - Ensures all `targetState` references in transitions exist.
  - Validates that every route has a corresponding UI state.
  - If `--actions` is passed, it checks that action handlers are correctly mapped [AGENTS.md:40-40]().

### 1.4 generate_action_tasks_from_nav_graph.mjs
This script performs a Breadth-First Search (BFS) over the generated navigation graph to identify all possible action sequences that lead to specific UI states or data changes. These sequences are exported as "action tasks" which serve as templates for benchmark tasks.

### 1.5 nav_path_finder.py
A Python utility used by the benchmark environment to find the shortest path between two UI states in a given app's navigation graph. This is critical for automated trajectory generation and state reset logic.

---

## 2. Navigation Artifact Data Flow

The following diagram illustrates how raw code declarations are transformed into JSON artifacts used by the simulator and benchmark.

**Navigation Artifact Generation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Declarative)"
        A["navigation.declaration.ts"]
        B["data/index.ts (Optional)"]
    end

    subgraph "Code Entity Space (Scripts)"
        C["build_nav_artifacts.mjs"]
        D["navigation_declaration_analyzer.mjs"]
        E["generate_action_tasks_from_nav_graph.mjs"]
    end

    subgraph "Generated Artifacts (public/)"
        F["*_nav_graph.json"]
        G["*_nav_graph_simplified.json"]
        H["*_data_graph.json"]
        I["*_action_tasks.json"]
    end

    A --> C
    B --> C
    C --> D
    D --> F
    D --> G
    C --> E
    E --> I
    D -- "with data" --> H
```
**Sources:** [scripts/build_nav_artifacts.mjs:26-44](), [AGENTS.md:24-35]()

---

## 3. Linting and Quality Tools

### 3.1 lint_store_getters.mjs
This script enforces a specific architectural constraint: **Zustand stores must not use getters inside actions**.
- **Reasoning:** Getters in actions can lead to stale state access during rapid transitions in the simulator.
- **Implementation:** It scans `state.ts` files in `apps/` and `system/` and flags any usage of `get()` within action definitions.

### 3.2 ESLint (Time Service Enforcement)
While not a standalone script in `scripts/`, the project uses a custom ESLint configuration to forbid the use of native `Date` objects.
- **Rule:** Bare `Date.now()` and `new Date()` are forbidden [AGENTS.md:22-22]().
- **Requirement:** Developers must use `TimeService` to ensure deterministic time within the simulator.

---

## 4. Environment & Helper Scripts

### 4.1 dev/ Helpers
- **Dist Clean:** Utility to wipe the `dist/` directory and reset the build environment.
- **App State Schema Export:** Generates a JSON schema representing the global state tree (`__SIM__.getState()`). This is used by the Python benchmark layer to validate state snapshots.

### 4.2 ime/ Dictionary Generation
The simulator includes a custom Input Method Editor (IME). Scripts in `scripts/ime/` process raw word frequency lists into the optimized dictionary format used by the virtual keyboard.

### 4.3 server/ Startup Scripts
- **start_nginx_gateway.sh:** Automates the generation of `nginx.conf` from a template (`nginx.source.conf`) and starts the Nginx process. It replaces placeholders like `__ROOT__` and `__PORT__` with absolute paths and configured ports.
- **api_gateway.py:** A Starlette-based proxy that handles communication between the simulator frontend and the Python backend services.

---

## 5. Benchmark Audit Tools

Located in `bench_env/scripts/` (referenced as part of the dev script ecosystem), these tools are used for task maintenance.

| Script | Purpose |
| :--- | :--- |
| `audit_tasks.py` | Checks task definitions for missing criteria, broken app references, or invalid difficulty bands. |
| `task_listing.py` | Generates the task catalogue in Markdown format or CLI list [bench_env/README.md:46-46](). |
| `run_explorer.mjs` | A Vite plugin/script that serves the trajectory viewer for analyzing agent performance. |

---

## 6. System Interaction Diagram

This diagram shows how development scripts bridge the gap between the React source code and the Python benchmark environment.

**System Integration: Code to Benchmark**
```mermaid
graph LR
    subgraph "Source Code (React/TS)"
        OS["os/OSContext.tsx"]
        APPS["apps/*/state.ts"]
        NAV["navigation.declaration.ts"]
    end

    subgraph "Intermediate Artifacts"
        SCHEMA["app_state_schema.json"]
        GRAPH["*_nav_graph.json"]
    end

    subgraph "Benchmark Environment (Python)"
        JUDGE["bench_env/judge/"]
        AGENT["bench_env/agent/"]
        FINDER["nav_path_finder.py"]
    end

    NAV -- "build_nav_artifacts.mjs" --> GRAPH
    APPS -- "schema_export.mjs" --> SCHEMA
    GRAPH --> FINDER
    SCHEMA --> JUDGE
    FINDER --> AGENT
```
**Sources:** [AGENTS.md:7-9](), [scripts/build_nav_artifacts.mjs:1-10](), [.gitignore:38-43]()

---

# Page: Browser Runtime API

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

# Page: State Snapshot API

# State Snapshot API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [apps/Alipay/data/defaults.json](apps/Alipay/data/defaults.json)
- [apps/Alipay/state.ts](apps/Alipay/state.ts)

</details>



The State Snapshot API provides a comprehensive, structured representation of the entire simulated mobile environment at a specific point in time. It is exposed via the global `window.__SIM__.getState()` function and serves as the primary data source for benchmark judging, state persistence, and cross-run validation.

## Overview and Purpose

The snapshot mechanism is designed to bridge the gap between the volatile React runtime and the deterministic requirements of a benchmark environment [os/OSContext.tsx:112-114](). By capturing the state of the OS, all registered services, and all installed applications, MobileGym allows agents and judges to inspect the world without relying on brittle DOM-based assertions.

### Key Use Cases
1.  **Deterministic Judging**: The `bench_env` layer captures an "initial" snapshot before an agent begins a task and a "final" snapshot after completion [bench_env/envs/mobile_env.py:145-150]().
2.  **State Isolation**: Ensuring that side effects from one task do not contaminate subsequent runs through storage isolation modes [os/OSContext.tsx:135-140]().
3.  **Trajectory Synthesis**: Recording state changes alongside user actions to build a complete picture of the episode.

---

## Output Schema Structure

The output of `__SIM__.getState()` is a JSON-serializable object containing two top-level keys: `os` and `apps`.

### 1. OS State (`os`)
The OS state contains global system configurations, hardware status, and shared provider data.

| Category | Key | Description |
| :--- | :--- | :--- |
| **Settings** | `os.settings` | Includes `global`, `system`, `secure`, and `appSpecific` settings (e.g., Font Scale, Dark Mode) [os/OsStateStore.ts:45-55](). |
| **Hardware** | `os.hardware` | Status of physical components like `battery` level, `audio` volume, and `connectivity` (WiFi/Mobile) [os/OsStateStore.ts:57-65](). |
| **Permissions** | `os.permissions` | A map of `AppId` to granted permissions (e.g., Location, Camera) [os/OsStateStore.ts:75-80](). |
| **Providers** | `os.providers` | Shared content databases: `contacts`, `sms`, and `media` [os/OsStateStore.ts:67-73](). |
| **Services** | `os.services` | State from singleton services like `clipboard` and `notifications` [os/OSContext.tsx:120-125](). |

### 2. App State Trees (`apps`)
The `apps` key is a dictionary where each key is an `AppId` and the value is the runtime state of that specific application [os/AppStateRegistry.ts:45-50]().

*   **Runtime Overlay**: Only state managed via `createAppStore` is included [os/createAppStore.ts:15-20]().
*   **Exclusion Rules**: Large "World Data" (e.g., the massive JSON blobs in `apps/Alipay/data/defaults.json`) is generally excluded from snapshots to keep them lightweight, unless explicitly moved into the app's Zustand store [apps/Alipay/state.ts:118-121]().

**Sources:** [os/OSContext.tsx:112-130](), [os/OsStateStore.ts:40-85](), [os/AppStateRegistry.ts:40-55]().

---

## Data Flow and Implementation

The snapshot is aggregated by the `OSContext` which queries various registries and stores.

### State Aggregation Diagram
This diagram illustrates how `__SIM__.getState()` collects data from disparate system entities.

```mermaid
graph TD
    subgraph "Global API Space"
        SIM["window.__SIM__.getState()"]
    end

    subgraph "Code Entity Space (OS Layer)"
        OS_STORE["OsStateStore.ts"]
        APP_REG["AppStateRegistry.ts"]
        NOTIF_SVC["NotificationService.ts"]
        CLIP_SVC["ClipboardService.ts"]
    end

    subgraph "App Layer"
        ALIPAY["Alipay/state.ts (Store)"]
        SETTINGS["Settings/state.ts (Store)"]
    end

    SIM --> OS_STORE
    SIM --> APP_REG
    SIM --> NOTIF_SVC
    SIM --> CLIP_SVC

    APP_REG -- "collects from" --> ALIPAY
    APP_REG -- "collects from" --> SETTINGS

    OS_STORE -- "provides" --> SETTINGS_DATA["os.settings"]
    OS_STORE -- "provides" --> HW_DATA["os.hardware"]
    NOTIF_SVC -- "provides" --> NOTIF_DATA["os.notifications"]
```
**Sources:** [os/OSContext.tsx:115-128](), [os/AppStateRegistry.ts:45-52](), [os/OsStateStore.ts:15-30]().

---

## Storage Isolation Modes

To prevent cross-run contamination in benchmark environments, MobileGym implements a storage isolation layer controlled by `window.__STORAGE_ISOLATION__`.

| Mode | Description | Implementation |
| :--- | :--- | :--- |
| `off` | Persistence is handled normally via browser `localStorage`. | Standard `OsStateStore` behavior. |
| `tab` | State is isolated to the current browser tab/session. | Uses `sessionStorage` or volatile in-memory stores [os/OsStateStore.ts:102-105](). |
| `load` | State is initialized from a provided snapshot and never persisted back. | `createVolatileOsStore` creates a non-writing facade [os/OsStateStore.ts:110-115](). |

**Sources:** [os/OSContext.tsx:135-145](), [os/OsStateStore.ts:100-120]().

---

## Bench_env Integration

The `bench_env` uses these snapshots to perform "Grounded Evaluation." Instead of parsing pixels to see if a contact was added, the judge compares the `os.providers.contacts` array between the `init` and `final` snapshots.

### Snapshot Lifecycle in Benchmarks
This diagram shows the relationship between the Python `bench_env` and the Browser State API.

```mermaid
sequenceDiagram
    participant B as bench_env (Python)
    participant P as Playwright (Browser)
    participant S as __SIM__ State API

    B->>P: evaluate("__SIM__.getState()")
    P->>S: getState()
    S-->>B: return InitialSnapshot
    Note over B: Agent performs actions...
    B->>P: evaluate("__SIM__.getState()")
    P->>S: getState()
    S-->>B: return FinalSnapshot
    Note over B: Judge compares Initial vs Final
```

### Judge Pattern: Expected Changes
The `CriteriaTask` class in Python uses the `expected_changes` field to define which parts of the snapshot should be inspected [bench_env/envs/mobile_env.py:160-165](). For example, if a task involves sending an SMS, the judge looks for a new entry in `os.providers.sms` that didn't exist in the initial snapshot.

**Sources:** [bench_env/envs/mobile_env.py:140-170](), [os/OSContext.tsx:112-120]().

---

# Page: Input & Control APIs

# Input & Control APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [apps/Alipay/hooks/useAlipayGestures.ts](apps/Alipay/hooks/useAlipayGestures.ts)

</details>



The Input & Control APIs provide the programmatic interface for interacting with the simulated mobile environment. These APIs are exposed via global window objects (`__SIM_INPUT__`, `__SIM_QUERY__`, `__SIM_TIME__`, `__SIM_LOCATION__`) and the OS facade (`__OS__`). They are primarily used by the benchmark environment ([`bench_env/`](bench_env/README.md)) via Playwright's `evaluate()` to orchestrate agent actions, inject sensor data, and control the simulation clock.

## Simulation Input API (`__SIM_INPUT__`)

The `__SIM_INPUT__` object provides low-level simulation of hardware and touch events. Unlike standard browser events, these are designed to mimic mobile interaction patterns used for trajectory synthesis and agent execution.

| Method | Description |
| :--- | :--- |
| `tap(x: number, y: number)` | Dispatches a pointer-down/pointer-up sequence at coordinates. |
| `longPress(x: number, y: number, duration?: number)` | Holds a pointer down at coordinates for a specified duration (default 500ms). |
| `swipe(x1: number, y1: number, x2: number, y2: number, duration?: number)` | Simulates a linear movement between two points. |
| `drag(x1: number, y1: number, x2: number, y2: number, duration?: number)` | Similar to swipe but specifically tagged as a drag action for trajectory logging. |
| `type(text: string)` | Injects text into the currently focused element via the simulated keyboard. |

**Sources:** [AGENTS.md:7-7](), [os/OSContext.tsx:1-50]()

---

## Simulation Query API (`__SIM_QUERY__`)

The `__SIM_QUERY__` API allows the benchmark environment to inspect the DOM and retrieve geometric information about UI elements. This is critical for mapping high-level "actions" (like "click the back button") to specific screen coordinates.

### Key Functions
- **`findElementRect(selector: string)`**: Returns the bounding client rect of an element matching a CSS selector.
- **`findElementByTrigger(triggerId: string)`**: Finds an element tagged with a specific `data-trigger-id`. This is used to locate elements defined in the `navigation.declaration.ts` of apps.
- **`getVisibleElements()`**: Returns a list of all elements currently visible in the viewport that possess `data-action-id` or `data-trigger-id` attributes.

**Sources:** [AGENTS.md:7-7](), [os/hooks/useTriggerGestures.ts:1-30]()

---

## OS Control APIs (`__OS__`)

The `__OS__` object provides high-level lifecycle and hardware control. These functions bypass the internal React state of apps to trigger system-level transitions.

### Lifecycle Methods
- **`handleBack()`**: Triggers the system back-key logic. This invokes the `BackDispatcher`, which checks priorities (e.g., closing a dialog before navigating an app back) [os/BackDispatcher.ts:1-20]().
- **`openApp(appId: string, options?: { params?: any, replace?: boolean })`**: Launches or switches to an app. If `replace: true`, it creates a new Task; otherwise, it reactivates an existing Task [os/hooks/useAppNavigationHandler.ts:70-80]().
- **`closeApp(appId: string)`**: Force-terminates an app and removes its Task from the TaskManager [os/TaskManager.ts:60-70]().

### Hardware & System Control
- **`setBatteryLevel(level: number)`**: Injects a specific battery percentage into the `OsStateStore`.
- **`setConnectivity(type: 'wifi' | 'mobile' | 'none')`**: Updates the simulated network status.

**Sources:** [os/OSContext.tsx:1-64](), [os/BackDispatcher.ts:1-30](), [os/TaskManager.ts:60-70]()

---

## Time & Location Injection

To ensure deterministic benchmarking, MobileGym forbids the use of native `Date.now()` and `navigator.geolocation`. Instead, all time and location data must be accessed via OS services, which are controlled by these APIs.

### `__SIM_TIME__`
Controls the `TimeService`.
- **`setSystemTime(timestamp: number)`**: Freezes or jumps the system clock to a specific Unix timestamp.
- **`advanceTime(ms: number)`**: Moves the simulated clock forward by a specific duration.

### `__SIM_LOCATION__`
Controls the `LocationService`.
- **`setLocation(lat: number, lng: number)`**: Injects GPS coordinates.
- **`setAccuracy(meters: number)`**: Sets the precision of the simulated GPS signal.

**Sources:** [AGENTS.md:22-22](), [os/OSContext.tsx:1-50]()

---

## Trajectory Synthesis Attributes

MobileGym uses custom DOM attributes to bridge the gap between the UI and the underlying navigation logic. These attributes are automatically applied via the `useTriggerGestures` hook and are used to synthesize trajectory data for training agents.

| Attribute | Purpose |
| :--- | :--- |
| `data-trigger-id` | Maps a DOM element to a specific `TransitionId` in the app's navigation declaration. |
| `data-trigger-type` | Defines the interaction type (e.g., `tap`, `longPress`, `back`). |
| `data-action-id` | The specific action resulting from the trigger (e.g., `GO_TO_SETTINGS`). |
| `data-action-params` | JSON-encoded parameters for the navigation transition. |

### Data Flow: Natural Language to Code Entity Space

The following diagram illustrates how a user-level "Back" action flows from the UI layer through the OS dispatchers to the underlying code entities.

**Diagram: Back Action Dispatch Flow**
```mermaid
graph TD
    User["User/Agent Action"] -- "Gesture (Edge Swipe/Button)" --> Hook["useTriggerGestures.ts"]
    Hook -- "Intercepts 'system.back'" --> OS_API["window.__OS__.handleBack()"]
    
    subgraph "OS Layer (os/)"
        OS_API --> Dispatcher["BackDispatcher.ts"]
        Dispatcher -- "Check Priority" --> Registry["BackDispatcher.registry"]
        
        Registry -- "Priority 1000" --> Dialog["PermissionDialog.tsx"]
        Registry -- "Priority 100" --> AppNav["useAppNavigationHandler.ts"]
    end
    
    AppNav -- "popTo / back()" --> Router["MemoryRouter (React Router)"]
    Router --> State["App State / UI Update"]
```
**Sources:** [os/hooks/useTriggerGestures.ts:70-75](), [os/BackDispatcher.ts:1-25](), [os/hooks/useAppNavigationHandler.ts:1-20]()

---

## Implementation Details: `useTriggerGestures`

The `useTriggerGestures` hook is the primary mechanism for binding interaction logic to the DOM while simultaneously exposing metadata for the `__SIM_QUERY__` API.

**Diagram: Input Binding & Metadata Association**
```mermaid
graph LR
    subgraph "App Component (apps/Alipay/...)"
        Component["Alipay Component"] -- "calls" --> AlipayHook["useAlipayGestures.ts"]
    end

    subgraph "OS Framework (os/hooks/)"
        AlipayHook -- "wraps" --> BaseHook["useTriggerGestures.ts"]
        BaseHook -- "returns" --> Bindings["bindTap / bindLongPress"]
    end

    Bindings -- "Injects Attributes" --> DOM["DOM Element"]
    
    subgraph "DOM Attributes"
        DOM -- "attr" --> T_ID["data-trigger-id='transfer'"]
        DOM -- "attr" --> A_ID["data-action-id='NAVIGATE_TO_TRANSFER'"]
    end

    QueryAPI["window.__SIM_QUERY__"] -- "Scans" --> DOM
```

### Example Usage in Apps
Apps utilize specialized hooks that wrap `useTriggerGestures` to provide type-safety for their specific `TransitionId` values.

```typescript
// From apps/Alipay/hooks/useAlipayGestures.ts
export function useAlipayGestures() {
  const { go } = useAppNavigate();
  const { bindTap } = useTriggerGestures<GestureId>({
    execute: (id, params) => {
      if (id === 'system.back') return;
      go(id, params); // Executes navigation based on TransitionId
    },
  });
  
  // ... returns bindings that apply data-trigger-* attributes
}
```

**Sources:** [apps/Alipay/hooks/useAlipayGestures.ts:9-37](), [os/hooks/useTriggerGestures.ts:1-80]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/designing-bench-task/SKILL.md](.claude/skills/designing-bench-task/SKILL.md)
- [.claude/skills/testing-bench-task/SKILL.md](.claude/skills/testing-bench-task/SKILL.md)
- [.claude/skills/writing-bench-task-judge/SKILL.md](.claude/skills/writing-bench-task-judge/SKILL.md)
- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [apps/Alipay/manifest.ts](apps/Alipay/manifest.ts)
- [apps/Alipay/navigation.declaration.ts](apps/Alipay/navigation.declaration.ts)
- [apps/Alipay/state.ts](apps/Alipay/state.ts)

</details>



This glossary defines codebase-specific terms, abbreviations, and domain concepts used across the MobileGym project. It serves as a technical reference for onboarding engineers to understand the mapping between simulated mobile concepts and their implementation in the React/Python stack.

## Core Architectural Terms

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **Activity** | A single screen or UI component within a Task. A Task can maintain a stack of Activities. | [os/TaskManager.ts:14-22]() |
| **AppId** | A unique string identifier for an application (e.g., `alipay`, `settings`). | [os/types.ts:1-5]() |
| **Content Provider** | A service that manages access to a structured set of data (Contacts, SMS, Media). | [os/OsStateStore.ts:30-40]() |
| **Intent** | An abstract description of an operation to be performed, used for cross-app communication. | [os/IntentResolver.ts:10-25]() |
| **Runtime Overlay** | The volatile Zustand state of an app that is captured in snapshots but reset on environment reload. | [os/AppStateRegistry.ts:5-15]() |
| **Shadow History** | A manual tracking of the `MemoryRouter` stack used to implement `popTo` and `finishActivity`. | [os/utils/memoryHistoryTracker.ts:1-10]() |
| **Task** | A "running instance" of an app in the OS, containing one or more Activities. | [os/TaskManager.ts:24-35]() |
| **World Data** | Static or large read-only JSON datasets (e.g., `defaults.json`) that are not part of the state snapshot. | [apps/Alipay/state.ts:83-84]() |

**Sources:** [os/TaskManager.ts](), [os/types.ts](), [os/IntentResolver.ts](), [os/AppStateRegistry.ts](), [apps/Alipay/state.ts]()

---

## OS Layer Concepts

### System Services
The simulator provides a set of "Services" that apps must use instead of native browser APIs to ensure determinism and allow the benchmark to control environmental factors.

*   **TimeService**: Replaces `new Date()` and `Date.now()`. Essential for tasks involving timestamps or scheduling. [os/TimeService.ts:1-15]()
*   **BackDispatcher**: Manages the hardware "Back" button logic using a priority-based registration system. [os/BackDispatcher.ts:10-30]()
*   **TaskManager**: Handles the lifecycle of Tasks and Activities, including `launchMode` logic. [os/TaskManager.ts:40-60]()

### State & Persistence
The OS state is split into **Persistent** (survives reloads) and **Volatile** (lost on reload).

*   **OsStateStore**: The central repository for hardware settings (Battery, Network), permissions, and provider data. [os/OsStateStore.ts:50-70]()
*   **Storage Isolation**: A mechanism to prevent cross-contamination between benchmark runs by isolating `localStorage` based on tab or load. [.env.example:65-70]()

**Sources:** [os/TimeService.ts](), [os/BackDispatcher.ts](), [os/TaskManager.ts](), [os/OsStateStore.ts](), [.env.example]()

---

## Benchmark Layer (bench_env)

### The CRUD Model
A methodology for classifying tasks to determine the correct evaluation strategy in `check_goals()`.

| CRUD Type | Strategy | Code Implementation Pattern |
|:---|:---|:---|
| **Create** | Diff | Compare `init` vs `current` state; verify new item existence. |
| **Delete** | Diff | Verify target ID exists in `init` but is absent in `current`. |
| **Modify** | Lookup | Use `init` to resolve identity; use `current` to verify the change. |
| **Query** | Read | Read ground truth from `init`; compare against `input.answer`. |

### Evaluation Entities
*   **JudgeInput**: Data structure passed to the judge containing `apps_init`, `apps` (final), `os_init`, `os`, and the agent's `answer`. [bench_env/docs/REFERENCE.md]()
*   **match_value**: A fuzzy matcher that extracts numbers or substrings from natural language responses. [.claude/skills/testing-bench-task/SKILL.md:14-24]()
*   **expected_changes**: A list of state paths that are allowed to change; used to detect unintended side effects. [bench_env/docs/REFERENCE.md]()

**Sources:** [.claude/skills/writing-bench-task-judge/SKILL.md:23-35](), [.claude/skills/testing-bench-task/SKILL.md](), [bench_env/docs/REFERENCE.md]()

---

## Navigation Artifacts
MobileGym uses a declarative navigation system. Artifacts are generated from `navigation.declaration.ts` files.

*   **Nav Graph**: A JSON representation of all possible routes and transitions within an app. [scripts/build_nav_artifacts.mjs:38-42]()
*   **Action Tasks**: A generated list of atomic UI actions (clicks, toggles) used for training or automated exploration. [scripts/build_nav_artifacts.mjs:42-44]()

**Sources:** [scripts/build_nav_artifacts.mjs](), [AGENTS.md:24-35]()

---

## System Architecture Diagram

This diagram bridges the Natural Language concepts of the mobile environment to the specific Code Entities that implement them.

### Natural Language to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User Interaction (Tap/Type)"]
        SysEvent["System Event (Back Button)"]
        AppState["App State (Balance/Settings)"]
        CrossApp["App Switching (Intent)"]
    end

    subgraph "Code Entity Space"
        InputAPI["window.__SIM_INPUT__"]
        BackDisp["BackDispatcher.ts"]
        Store["Zustand Store (state.ts)"]
        IntentRes["IntentResolver.ts"]
        TaskMgr["TaskManager.ts"]
    end

    UserAction --> InputAPI
    SysEvent --> BackDisp
    AppState --> Store
    CrossApp --> IntentRes
    IntentRes --> TaskMgr
```
**Sources:** [AGENTS.md:7-10](), [os/TaskManager.ts](), [os/BackDispatcher.ts](), [os/IntentResolver.ts]()

---

## Task Evaluation Data Flow

This diagram illustrates how a benchmark task moves from initialization to judging, highlighting the role of state snapshots.

### Benchmark Data Flow
```mermaid
sequenceDiagram
    participant Runner as bench_env/run.py
    participant Sim as Browser Simulator
    participant Task as BaseTask (_prepare)
    participant Judge as check_goals()

    Runner->>Sim: reset()
    Task->>Sim: Inject World Data / Init State
    Sim-->>Runner: Capture apps_init / os_init
    Runner->>Sim: Execute Agent Trajectory
    Sim-->>Runner: Capture final apps / os
    Runner->>Judge: Pass JudgeInput (init + final)
    Note over Judge: Apply CRUD Strategy
    Judge-->>Runner: Return JudgeResult (passed: bool)
```
**Sources:** [.claude/skills/writing-bench-task-judge/SKILL.md:88-96](), [.claude/skills/designing-bench-task/SKILL.md:30-40]()