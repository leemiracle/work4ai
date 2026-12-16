<!-- source: DeepWiki mcp.deepwiki.com · repo walkinglabs/learn-harness-engineering · page 3 Hands-On Projects · fetched 2026-11-13 -->

# Hands-On Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/en/projects/index.md](docs/en/projects/index.md)
- [docs/zh/projects/index.md](docs/zh/projects/index.md)

</details>



The "Hands-On Projects" section of the Learn Harness Engineering curriculum provides a practical, evolutionary path for building a robust environment around AI coding agents. While LLMs provide the reasoning "intelligence," the **Harness** provides the reliability, state management, and verification necessary for production-grade engineering tasks.

The projects are centered around an **Electron-based Personal Knowledge Base** application. Over six stages, you will evolve this application and its surrounding harness from a fragile, prompt-only setup into a highly observable, self-verifying system.

## Project Evolution Strategy

The curriculum uses a **Starter/Solution** pattern. Each project exists in two states:
- `starter/`: A workspace with specific "harness gaps" for you to fix.
- `solution/`: A reference implementation showing the completed harness and application features.

Projects are cumulative; the `starter` for Project $N+1$ is typically derived from the `solution` of Project $N$. This chain demonstrates how a harness grows in complexity alongside the application it governs [CLAUDE.md:49-49]().

### The Cumulative Chain

| Project | Focus | Primary Goal |
| :--- | :--- | :--- |
| **01** | Baseline vs. Minimal | Prove that rules (Harness) outperform raw prompts. |
| **02** | Agent-Readable Workspace | Structure the repo so the agent can "self-onboard." |
| **03** | Multi-Session Continuity | Ensure the agent can resume work after a context reset. |
| **04** | Incremental Indexing | Introduce runtime feedback and automated tool execution. |
| **05** | Grounded QA Verification | Use multi-agent evaluation to prevent "hallucinated victory." |
| **06** | Runtime Observability | Build the "Capstone" with full logging and clean-state resets. |

**Sources:** [README.md:60-77](), [docs/en/projects/index.md:9-14](), [CLAUDE.md:49-49]()

---

## 3.1 Projects 01–03: Building the Foundation

The first three projects focus on the transition from **Natural Language Prompts** to **File-Based State**. You will move away from copy-pasting instructions into a chat UI and toward a system where the agent reads its "brain" from the disk.

*   **Project 01**: Establishes the baseline. You compare a "Prompt-Only" agent against one guided by a `CLAUDE.md` file.
*   **Project 02**: Introduces the `AGENTS.md` entry point and structured `docs/` for progressive disclosure.
*   **Project 03**: Solves the "Context Anxiety" problem by implementing `progress.md` and `session-handoff.md` to track state across restarts.

For details, see [Projects 01–03: Building the Foundation](#3.1).

**Sources:** [docs/en/projects/index.md:9-11](), [README.md:119-120]()

---

## 3.2 Projects 04–06: Advanced Harness Features

The latter half of the course shifts focus from static organization to **Dynamic Verification**. Here, the harness acts as a "governor" that prevents the agent from committing code that hasn't been verified.

*   **Project 04**: Implements `init.sh` and automated test loops to provide immediate runtime feedback.
*   **Project 05**: Introduces an "Evaluator" role. You will build a verification gate that uses a second agent to check the first agent's work against a rubric.
*   **Project 06**: The Capstone. Integrates structured logging, `clean-state-checklist.md`, and a full E2E pipeline where the agent only stops when verification passes.

For details, see [Projects 04–06: Advanced Harness Features](#3.2).

**Sources:** [docs/en/projects/index.md:12-14](), [README.md:121-124]()

---

## 3.3 Shared Application Foundation

All projects are built on a shared technical stack to ensure consistency. This foundation is a multi-process Electron application written in TypeScript and React.

### System Architecture to Code Mapping

The following diagram maps the conceptual application layers to the specific directory structure and code entities found in `projects/shared/` and individual project folders.

**Application Entity Map**
```mermaid
graph TD
    subgraph "Renderer Process (UI)"
        A["React Components"] --> B["useContext(AppContext)"]
        B --> C["window.electronAPI"]
    end

    subgraph "Preload Script"
        C -- "Exposes" --> D["contextBridge.exposeInMainWorld"]
        D -- "Uses" --> E["ipcRenderer.invoke()"]
    end

    subgraph "Main Process (Node.js)"
        E -- "IPC_CHANNELS" --> F["ipcMain.handle()"]
        F --> G["Service Layer"]
        
        subgraph "Services"
            G --> H["DocumentService"]
            G --> I["IndexingService"]
            G --> J["QaService"]
            G --> K["PersistenceService"]
        end
    end

    subgraph "Data Layer (Disk)"
        H & K --> L["JSON/Text Files"]
    end
```

### Core Code Entities

| Entity | Role | File Reference |
| :--- | :--- | :--- |
| `IPC_CHANNELS` | Single source of truth for cross-process communication. | [src/shared/types.ts:1-50]() |
| `DocumentService` | Manages the CRUD operations for knowledge base entries. | [src/services/DocumentService.ts:1-100]() |
| `contextBridge` | The security boundary between the UI and Node.js. | [src/preload/index.ts:1-30]() |
| `main.ts` | Entry point for window management and service init. | [src/main/main.ts:1-60]() |

For details on the underlying application architecture, see [Shared Application Foundation](#3.3).

**Sources:** [CLAUDE.md:42-48](), [CLAUDE.md:53-55]()

---

