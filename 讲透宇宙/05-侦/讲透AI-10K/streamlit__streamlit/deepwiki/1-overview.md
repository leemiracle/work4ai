<!-- source: DeepWiki mcp.deepwiki.com · repo streamlit/streamlit · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/.gitignore](.claude/.gitignore)
- [.claude/agents/qa-testing-feature.md](.claude/agents/qa-testing-feature.md)
- [.claude/agents/reviewing-local-changes.md](.claude/agents/reviewing-local-changes.md)
- [.claude/agents/simplifying-local-changes.md](.claude/agents/simplifying-local-changes.md)
- [.claude/commands/qa-testing-feature.md](.claude/commands/qa-testing-feature.md)
- [.claude/skills/AGENTS.md](.claude/skills/AGENTS.md)
- [.claude/skills/finalizing-pr/SKILL.md](.claude/skills/finalizing-pr/SKILL.md)
- [.claude/skills/implementing-feature/SKILL.md](.claude/skills/implementing-feature/SKILL.md)
- [.claude/skills/understanding-streamlit-architecture/SKILL.md](.claude/skills/understanding-streamlit-architecture/SKILL.md)
- [.claude/skills/understanding-streamlit-architecture/references/backend.md](.claude/skills/understanding-streamlit-architecture/references/backend.md)
- [.claude/skills/understanding-streamlit-architecture/references/element-identity.md](.claude/skills/understanding-streamlit-architecture/references/element-identity.md)
- [.claude/skills/understanding-streamlit-architecture/references/frontend.md](.claude/skills/understanding-streamlit-architecture/references/frontend.md)
- [.cursor/.gitignore](.cursor/.gitignore)
- [.cursor/rules/overview.mdc](.cursor/rules/overview.mdc)
- [.cursor/rules/python.mdc](.cursor/rules/python.mdc)
- [.cursor/rules/skills.mdc](.cursor/rules/skills.mdc)
- [.cursor/rules/typescript.mdc](.cursor/rules/typescript.mdc)
- [.github/.gitignore](.github/.gitignore)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/instructions/python.instructions.md](.github/instructions/python.instructions.md)
- [.github/instructions/skills.instructions.md](.github/instructions/skills.instructions.md)
- [.github/instructions/typescript.instructions.md](.github/instructions/typescript.instructions.md)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [e2e_playwright/st_query_params_history.py](e2e_playwright/st_query_params_history.py)
- [e2e_playwright/st_query_params_history_test.py](e2e_playwright/st_query_params_history_test.py)
- [e2e_playwright/st_rerun.py](e2e_playwright/st_rerun.py)
- [e2e_playwright/st_rerun_test.py](e2e_playwright/st_rerun_test.py)
- [frontend/AGENTS.md](frontend/AGENTS.md)
- [lib/AGENTS.md](lib/AGENTS.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/SKILL.md](lib/streamlit/.agents/skills/developing-with-streamlit/SKILL.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/api-reference.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/api-reference.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/best-practices.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/best-practices.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/custom-components-v2.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/custom-components-v2.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/data-display.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/data-display.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/design.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/design.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/markdown.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/markdown.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/multipage-apps.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/multipage-apps.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/performance.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/performance.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/selection-widgets.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/selection-widgets.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/server-asgi.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/server-asgi.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/session-state.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/session-state.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/testing.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/testing.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/theme.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/theme.md)
- [scripts/assets/code-review-instructions.md](scripts/assets/code-review-instructions.md)
- [scripts/generate_agent_rules.py](scripts/generate_agent_rules.py)
- [specs/2026-04-08-cache-background-refresh/product-spec.md](specs/2026-04-08-cache-background-refresh/product-spec.md)
- [wiki/README.md](wiki/README.md)
- [wiki/code-style-guide.md](wiki/code-style-guide.md)
- [wiki/new-feature-guide.md](wiki/new-feature-guide.md)
- [wiki/release-process.md](wiki/release-process.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to the Streamlit codebase architecture, core components, and fundamental design principles. Streamlit is designed to transform standard Python scripts into interactive web applications through a unified client-server architecture [README.md:9-11](). 

This is a parent page. For deep technical details on repository layout, installation, and setup, see [Getting Started & Repository Layout](#1.1). For contribution workflows, style guides, and agent rules, see [Contributing & Agent Rules](#1.2).

**Sources:** [README.md:9-11](), [CONTRIBUTING.md:1-5]()

---

## What is Streamlit & Core Architecture

Streamlit combines a Python-based backend server with a React-typescript frontend. The user's Python script serves as the single source of truth for the user interface. When an interaction occurs, widget states are sent via WebSocket to the backend, which executes the script and streams back incremental UI updates ("deltas") using Protocol Buffers [.github/copilot-instructions.md:7-11]().

### System Architecture Overview

```mermaid
graph TB
    subgraph "Build_System" ["Build System & Monorepo"]
        YarnWS["Yarn Workspaces<br/>frontend/package.json"]
        Vite["Vite Bundler<br/>frontend/app/package.json"]
        Protobuf["Protocol Buffers Schema<br/>proto/streamlit/proto/"]
        
        Protobuf -->|generates| PyProto["Python proto classes<br/>lib/streamlit/proto/"]
        Protobuf -->|generates| TSProto["TypeScript definitions<br/>frontend/protobuf/"]
        Vite -->|outputs static assets| StaticAssets["lib/streamlit/static/"]
    end
    
    subgraph "Frontend_Space" ["React Frontend (TypeScript)"]
        AppTsx["App component<br/>frontend/app/src/App.tsx"]
        ConnMgr["ConnectionManager<br/>frontend/lib/src/connection/"]
        Widgets["Widget Components<br/>frontend/lib/src/components/"]
    end
    
    subgraph "Backend_Space" ["Python Backend Server"]
        Runtime["Runtime Singleton<br/>lib/streamlit/runtime/runtime.py"]
        Server["Tornado Server<br/>lib/streamlit/web/server/server.py"]
        AppSession["AppSession Manager<br/>lib/streamlit/runtime/app_session.py"]
        ScriptRunner["ScriptRunner<br/>lib/streamlit/runtime/scriptrunner/"]
        DeltaGen["DeltaGenerator<br/>lib/streamlit/delta_generator.py"]
    end
    
    subgraph "Communication" ["WebSocket Transport"]
        WSHandler["BrowserWebSocketHandler<br/>lib/streamlit/web/server/"]
        ForwardMsg["ForwardMsg<br/>(Backend to Frontend)"]
        BackMsg["BackMsg<br/>(Frontend to Backend)"]
    end
    
    Server -->|creates| Runtime
    Runtime -->|manages| AppSession
    AppSession -->|executes via| ScriptRunner
    ScriptRunner -->|uses| DeltaGen
    DeltaGen -->|enqueues| ForwardMsg
    ForwardMsg -->|via| WSHandler
    WSHandler -->|delivers to| AppTsx
    AppTsx -->|renders| Widgets
    Widgets -->|user interactions| BackMsg
    BackMsg -->|via| WSHandler
    WSHandler -->|delivers to| AppSession
```

**Sources:** [.github/copilot-instructions.md:7-29](), [lib/streamlit/runtime/runtime.py:1-50]()

---

## Communication Flow

#### Message Flow Sequence Diagram

```mermaid
sequenceDiagram
    participant User
    participant App["App.tsx<br/>(frontend/app/src/App.tsx)"]
    participant Conn["ConnectionManager<br/>(frontend/lib/src/connection/)"]
    participant Server["BrowserWebSocketHandler<br/>(lib/streamlit/web/server/)"]
    participant Session["AppSession<br/>(lib/streamlit/runtime/app_session.py)"]
    participant Runner["ScriptRunner<br/>(lib/streamlit/runtime/scriptrunner/)"]
    participant API["DeltaGenerator<br/>(lib/streamlit/delta_generator.py)"]
    
    User->>App: "Interact with widget (e.g. Slider)"
    App->>Conn: "sendMessage(BackMsg)"
    Conn->>Server: "WebSocket Binary (BackMsg)"
    Server->>Session: "handle_backmsg()"
    Session->>Runner: "request_rerun(client_state)"
    
    Note over Runner: "Script Execution Loop"
    
    Runner->>API: "st.write('Hello')"
    API->>Session: "enqueue(ForwardMsg)"
    Session->>Server: "flush_browser_queue()"
    Server->>Conn: "WebSocket Binary (ForwardMsg)"
    Conn->>App: "handleMessage(ForwardMsg)"
    App->>User: "Update UI Render Tree"
```

**Sources:** [frontend/lib/package.json:63](), [frontend/app/package.json:35](), [lib/streamlit/runtime/app_session.py:1-60]()

---

## 1.1 Getting Started & Repository Layout

The Streamlit repository is structured into backend Python packages, frontend TypeScript workspaces, protocol buffer definitions, and testing suites. 

- **Repository Layout**: Key directories include `lib/` for backend Python code, `frontend/` for the React web application and libraries, `proto/` for message schemas, and `e2e_playwright/` for end-to-end tests [.github/copilot-instructions.md:13-34]().
- **Initialization & Local Apps**: Development environments are bootstrapped using `make` commands and `uv` for Python dependency management [.github/copilot-instructions.md:36-46](). Local apps can be executed via `streamlit run` or debugging wrappers [.github/copilot-instructions.md:79-88]().

For detailed directory maps, installation steps, and instructions on running a local app, see [Getting Started & Repository Layout](#1.1).

**Sources:** [.github/copilot-instructions.md:13-88](), [README.md:20-50]()

---

## 1.2 Contributing & Agent Rules

Streamlit maintains strict code quality standards, automated linting, and developer workflows for maintainers and AI agents.

- **Contributing Workflow**: Pull request expectations, bug reporting templates, and review guidelines are outlined in `CONTRIBUTING.md` [CONTRIBUTING.md:16-91]().
- **Agent Rules & Synchronization**: Automated agent guidelines (`AGENTS.md`, `.cursor/`, `.claude/`) define coding style, TypeScript strictness, and performance hot paths [.cursor/rules/typescript.mdc:1-76](). These rules are synchronized across tools via `scripts/generate_agent_rules.py` [.cursor/rules/typescript.mdc:7]().

For detailed contribution workflows, code style guides, and agent configurations, see [Contributing & Agent Rules](#1.2).

**Sources:** [CONTRIBUTING.md:16-112](), [.cursor/rules/typescript.mdc:1-32]()

---

## Key Design Principles

1. **Script as UI Definition**: The Python script acts as the direct specification for the user interface state [README.md:9-15]().
2. **Unidirectional Data Flow**: User actions on widgets trigger state updates that flow back to the backend to execute script reruns [.github/copilot-instructions.md:7-11]().
3. **Incremental Deltas**: The backend transmits efficient protobuf-encoded delta messages rather than full UI trees [.github/copilot-instructions.md:11]().
4. **Strict Type Contracts**: Protocol definitions in `proto/` maintain strict type safety across the Python and TypeScript boundary [.github/copilot-instructions.md:11]().

**Sources:** [README.md:9-18](), [.github/copilot-instructions.md:7-11]()

---

