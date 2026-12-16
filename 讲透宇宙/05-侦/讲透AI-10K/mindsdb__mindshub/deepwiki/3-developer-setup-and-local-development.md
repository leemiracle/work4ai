<!-- source: DeepWiki mcp.deepwiki.com · repo mindsdb/mindshub · page 3 Developer Setup and Local Development · fetched 2026-11-19 -->

# Developer Setup and Local Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [docs/setup.html](docs/setup.html)

</details>



This page serves as the high-level entry point for engineers setting up the MindsHub platform for local development. It outlines the two primary execution paths—**Local Source** (web-based) and **Electron Desktop Server**—and explains the specialized Git submodule workflow used to manage the multi-repo architecture.

## Execution Paths

The platform supports two distinct ways to run the environment locally. Both paths share the same underlying data persistence layer but differ in how they package and execute the backend services.

| Path | Execution Method | Primary Use Case |
| :--- | :--- | :--- |
| **Local Source** | `make dev` / `make dev-web` | Rapid frontend and API development with Hot Module Replacement (HMR) and Python `--reload`. |
| **Desktop Server** | `make app` / `make app-local` | Testing the Electron integration, auto-update logic, and `uv tool` installation flow. |

For a deep dive into the specific commands for these paths, see [Makefile Reference and Module-Branch Workflow](#3.2).

### System Component Association
The following diagram bridges the high-level run paths to the specific code entities and scripts responsible for their execution.

**Run Path to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Local Source Path"
        A["make dev-web"] --> B["frontend/package.json: dev:web"]
        B --> C["vite --mode development"]
        C --> D["cowork-server (local venv)"]
    end

    subgraph "Desktop Server Path"
        E["make app"] --> F["frontend/src/main/index.ts"]
        F --> G["ensureServer()"]
        G --> H["uv tool install cowork-server"]
    end

    D -- "Shared DB" --> I["~/.cowork/cowork.db"]
    H -- "Shared DB" --> I
```
Sources: [CLAUDE.md:89-99](), [frontend/src/main/server-source.ts:1-20]() (implied by logic in CLAUDE.md)

---

## Getting Started

Setting up the environment requires specific versions of Node.js, Python, and the `uv` package manager. Because the project relies on four submodules (`frontend`, `core_api`, `core_agent`, and `data-vault`), the initialization process involves recursive cloning and specific environment variable configurations.

**Key Requirements:**
*   **Submodule Initialization:** The repository uses an `ignore = all` strategy in `.gitmodules` to keep the parent repository clean during active development [CLAUDE.md:74-77]().
*   **Authentication Bypass:** For local web development, `VITE_SKIP_AUTH=true` must be set to bypass Keycloak redirects [CLAUDE.md:142-150]().
*   **API Keys:** An `ANTON_ANTHROPIC_API_KEY` is generally required for the agentic pipeline to function.

For step-by-step instructions, see [Environment Setup](#3.1).

---

## Development Workflow

The platform uses a "Module-Branch" workflow facilitated by a `Makefile`. This allows developers to work on feature branches across different repositories simultaneously without causing noise in the superproject's `git status`.

**Workflow Summary:**
1.  **Define Refs:** Set desired branches for each submodule in `dev.env` [CLAUDE.md:79-85]().
2.  **Sync State:** Use `make use` to check out the specified branches across all submodules [CLAUDE.md:92-92]().
3.  **Iterate:** Run `make dev` for live-reloading development [CLAUDE.md:99-99]().
4.  **Pin:** Use `make pin` to update the superproject's pointers once changes are merged [CLAUDE.md:101-101]().

For the full command reference and branch management details, see [Makefile Reference and Module-Branch Workflow](#3.2).

---

## Data and Recovery

Both the local source and the Electron app store persistent data (SQLite databases, logs, and artifacts) in two hidden directories in the user's home folder: `~/.cowork` and `~/.anton` [CLAUDE.md:175-176]().

**Persistence Mapping**
```mermaid
graph LR
    subgraph "User Home Directory"
        DOT_COWORK[".cowork/"]
        DOT_ANTON[".anton/"]
    end

    subgraph "Code Entities"
        DB["cowork.db"]
        KEY["anton.env"]
    end

    DOT_COWORK --> DB
    DOT_ANTON --> KEY
    
    DB -- "Accessed by" --> API["backend/core_api"]
    KEY -- "Accessed by" --> AGENT["backend/core_agent"]
```
Sources: [CLAUDE.md:107-109](), [CLAUDE.md:175-176]()

If the environment becomes unstable due to database migration mismatches between the desktop app and the dev server, the `make flush` command provides a "factory reset" for the local development environment [CLAUDE.md:160-165]().

For details on state management and recovery, see [Data Persistence and the make flush Recovery Procedure](#3.3).

---

