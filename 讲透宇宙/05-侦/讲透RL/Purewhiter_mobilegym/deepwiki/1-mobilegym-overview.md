<!-- source: DeepWiki mcp.deepwiki.com · repo Purewhiter/mobilegym · page 1 MobileGym Overview · fetched 2026-12-07 -->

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

