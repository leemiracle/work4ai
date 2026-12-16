# Page: Overview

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

# Page: Getting Started & Repository Layout

# Getting Started & Repository Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [NOTICES](NOTICES)
- [README.md](README.md)
- [e2e_playwright/st_dataframe_styler_support.py](e2e_playwright/st_dataframe_styler_support.py)
- [frontend/app/package.json](frontend/app/package.json)
- [frontend/component-lib/package.json](frontend/component-lib/package.json)
- [frontend/component-v2-lib/package.json](frontend/component-v2-lib/package.json)
- [frontend/connection/package.json](frontend/connection/package.json)
- [frontend/eslint-plugin-streamlit-custom/package.json](frontend/eslint-plugin-streamlit-custom/package.json)
- [frontend/lib/package.json](frontend/lib/package.json)
- [frontend/package.json](frontend/package.json)
- [frontend/protobuf/package.json](frontend/protobuf/package.json)
- [frontend/typescript-config/package.json](frontend/typescript-config/package.json)
- [frontend/utils/package.json](frontend/utils/package.json)
- [frontend/yarn.lock](frontend/yarn.lock)
- [lib/pyproject.toml](lib/pyproject.toml)
- [lib/streamlit/git_util.py](lib/streamlit/git_util.py)
- [lib/streamlit/runtime/caching/hashing.py](lib/streamlit/runtime/caching/hashing.py)
- [lib/tests/streamlit/git_util_test.py](lib/tests/streamlit/git_util_test.py)
- [lib/tests/streamlit/runtime/caching/hashing_test.py](lib/tests/streamlit/runtime/caching/hashing_test.py)
- [proto/streamlit/proto/BackMsg.proto](proto/streamlit/proto/BackMsg.proto)
- [proto/streamlit/proto/ForwardMsg.proto](proto/streamlit/proto/ForwardMsg.proto)
- [proto/streamlit/proto/GitInfo.proto](proto/streamlit/proto/GitInfo.proto)
- [pyproject.toml](pyproject.toml)
- [scripts/audit_frontend_licenses.py](scripts/audit_frontend_licenses.py)
- [scripts/check_license_headers.py](scripts/check_license_headers.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope
This page details the repository directory structure, workspace configuration, build orchestration via Makefiles and package managers (`uv` and `yarn`), and the steps required to initialize a local development environment and run a Streamlit application from source.

---

## Repository Directory Map
Streamlit is organized as a monorepo containing Python backend packages, React frontend workspaces, protocol buffer definitions, and testing infrastructures.

```
streamlit/
├── lib/                   # Python package source code (streamlit package) & unit tests
├── frontend/              # Yarn 4 monorepo containing React workspaces
├── proto/                 # Protocol Buffer (.proto) definitions for RPC/messages
├── e2e_playwright/        # Playwright-based end-to-end tests and test apps
├── scripts/               # Automation scripts (linting, release, agent rules)
├── specs/                 # Architectural specifications and change proposals
└── wiki/                  # Technical documentation wiki sources
```

### Directory Breakdown
- **`lib/`**: Contains the core Python implementation of Streamlit, including the server runtime, session management, caching, widgets, and Python unit tests.
- **`frontend/`**: Houses the React application (`@streamlit/app`), shared libraries (`@streamlit/lib`, `@streamlit/connection`, `@streamlit/utils`), and protobuf bindings [frontend/package.json:5-14]().
- **`proto/`**: Defines the wire protocol between backend and frontend via Protocol Buffers (`ForwardMsg.proto`, `BackMsg.proto`, etc.).
- **`e2e_playwright/`**: Contains end-to-end test scenarios and test applications validated using Playwright.
- **`scripts/`**: Helper scripts for codebase maintenance, dependency synchronization, license checks, and code generation [.pre-commit-config.yaml:40-124]().
- **`specs/`**: Formal RFCs and design documents for major architectural changes.
- **`wiki/`**: Markdown files powering the internal technical wiki.

```
Title: "Repository Architecture Overview"
graph TD
    Root["streamlit/ (Repository Root)"] --> Lib["lib/ (Python Backend)"]
    Root --> Frontend["frontend/ (React Monorepo)"]
    Root --> Proto["proto/ (Protobuf Schemas)"]
    Root --> E2E["e2e_playwright/ (E2E Tests)"]
    Root --> Scripts["scripts/ (Tooling Automation)"]

    Frontend --> App["app/ (@streamlit/app)"]
    Frontend --> FrontendLib["lib/ (@streamlit/lib)"]
    Frontend --> Connection["connection/ (@streamlit/connection)"]
    Frontend --> Protobuf["protobuf/ (@streamlit/protobuf)"]

    Proto --> ProtoFiles["*.proto definitions"]
    ProtoFiles -->|Generated via protoc| Lib
    ProtoFiles -->|Generated via buf/yarn| Frontend
```
*Sources: [frontend/package.json:5-14](), [Makefile:123-134]()*

---

## Build & Initialization Infrastructure
Streamlit uses a combination of `uv` for Python dependency management and Yarn 4 for frontend workspace orchestration. The root `Makefile` orchestrates these tools [Makefile:72-74]().

### Prerequisites
- Python >= 3.10 [pyproject.toml:30]
- `uv` (Fast Python package installer and resolver) [Makefile:158-161]()
- Node.js & Yarn 4 (for frontend compilation) [frontend/package.json:60]()
- Protocol Buffers compiler (`protoc` >= 3.20) [Makefile:35, 115-122]()

### Initialization Steps
To perform a full repository initialization (installing Python dependencies, building frontend packages, and compiling protobuf definitions), run [Makefile:72-74]():

```bash
make init
```

This target executes three sequential phases:
1. **`python-init`**: Installs Python dependencies via `uv sync` and sets up the `lib/` package in editable mode [Makefile:147-169](), [pyproject.toml:58-59]().
2. **`frontend-init`**: Installs workspace dependencies inside `frontend/` using Yarn.
3. **`protobuf`**: Compiles `.proto` definitions into Python modules (`*_pb2.py`) in `lib/streamlit/proto/` and TypeScript/JavaScript bindings in `frontend/protobuf/` [Makefile:106-134]().

```
Title: "Environment Initialization Data Flow"
sequenceDiagram
    participant User as Developer
    participant Make as Makefile
    participant UV as uv (Python)
    participant Protoc as protoc
    participant Yarn as Yarn (Frontend)

    User->>Make: make init
    Make->>UV: python-init (uv sync)
    UV-->>Make: Python environment ready (editable lib/)
    Make->>Protoc: protobuf compilation
    Protoc-->>Make: lib/streamlit/proto/*_pb2.py
    Make->>Yarn: frontend-init & generate-protobuf
    Yarn-->>Make: Frontend artifacts built
    Make-->>User: Initialization complete
```
*Sources: [Makefile:72-135](), [pyproject.toml:26-60]*

---

## Running a Local App
Once the environment is initialized, you can run any local Streamlit application using the CLI entrypoint installed via the editable `lib/` package [pyproject.toml:58-59]().

### Quickstart Example
1. Create a test script named `streamlit_app.py` [README.md:39-45]():
   ```python
   import streamlit as st

   x = st.slider("Select a value")
   st.write(x, "squared is", x * x)
   ```

2. Run the application via the `streamlit` CLI:
   ```bash
   streamlit run streamlit_app.py
   ```

### Execution Mechanics
When `streamlit run` is executed:
- The bootstrap module sets up the Tornado/Starlette web server and runtime singletons.
- The `ScriptRunner` loads `streamlit_app.py`, executing user code inside a controlled thread.
- UI elements defined via `st.*` calls generate delta messages sent over WebSockets to the React frontend (`@streamlit/app`), which renders the component tree.

```
Title: "Local App Execution Workflow"
graph LR
    CLI["streamlit run"] --> Server["Starlette / Tornado Server"]
    Server --> Runner["ScriptRunner"]
    Runner -->|Executes| UserScript["streamlit_app.py"]
    UserScript -->|Delta Commands| Protocol["ForwardMsg Protobuf"]
    Protocol --> WebSocket["WebSocket Stream"]
    WebSocket --> Frontend["React App (@streamlit/app)"]
```
*Sources: [README.md:35-50]()*

---
Sources: [frontend/package.json:5-14](), [Makefile:72-135](), [pyproject.toml:26-60](), [README.md:35-50]()

---

# Page: Contributing & Agent Rules

# Contributing & Agent Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/.gitignore](.claude/.gitignore)
- [.claude/agents/fixing-pr.md](.claude/agents/fixing-pr.md)
- [.claude/agents/qa-testing-feature.md](.claude/agents/qa-testing-feature.md)
- [.claude/agents/reviewing-local-changes.md](.claude/agents/reviewing-local-changes.md)
- [.claude/agents/simplifying-local-changes.md](.claude/agents/simplifying-local-changes.md)
- [.claude/commands/fixing-pr.md](.claude/commands/fixing-pr.md)
- [.claude/commands/qa-testing-feature.md](.claude/commands/qa-testing-feature.md)
- [.claude/commands/reviewing-local-changes.md](.claude/commands/reviewing-local-changes.md)
- [.claude/commands/simplifying-local-changes.md](.claude/commands/simplifying-local-changes.md)
- [.claude/hooks/pre_bash_redirect.py](.claude/hooks/pre_bash_redirect.py)
- [.claude/hooks/stop_check.sh](.claude/hooks/stop_check.sh)
- [.claude/settings.json](.claude/settings.json)
- [.claude/skills/AGENTS.md](.claude/skills/AGENTS.md)
- [.claude/skills/addressing-pr-review-comments/SKILL.md](.claude/skills/addressing-pr-review-comments/SKILL.md)
- [.claude/skills/checking-changes/SKILL.md](.claude/skills/checking-changes/SKILL.md)
- [.claude/skills/finalizing-pr/SKILL.md](.claude/skills/finalizing-pr/SKILL.md)
- [.claude/skills/fixing-streamlit-ci/SKILL.md](.claude/skills/fixing-streamlit-ci/SKILL.md)
- [.claude/skills/implementing-feature/SKILL.md](.claude/skills/implementing-feature/SKILL.md)
- [.cursor/.gitignore](.cursor/.gitignore)
- [.cursor/hooks.json](.cursor/hooks.json)
- [.cursor/rules/e2e_playwright.mdc](.cursor/rules/e2e_playwright.mdc)
- [.cursor/rules/overview.mdc](.cursor/rules/overview.mdc)
- [.cursor/rules/python.mdc](.cursor/rules/python.mdc)
- [.cursor/rules/python_lib.mdc](.cursor/rules/python_lib.mdc)
- [.cursor/rules/python_tests.mdc](.cursor/rules/python_tests.mdc)
- [.cursor/rules/skills.mdc](.cursor/rules/skills.mdc)
- [.cursor/rules/typescript.mdc](.cursor/rules/typescript.mdc)
- [.github/.gitignore](.github/.gitignore)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/instructions/e2e_playwright.instructions.md](.github/instructions/e2e_playwright.instructions.md)
- [.github/instructions/python.instructions.md](.github/instructions/python.instructions.md)
- [.github/instructions/python_lib.instructions.md](.github/instructions/python_lib.instructions.md)
- [.github/instructions/python_tests.instructions.md](.github/instructions/python_tests.instructions.md)
- [.github/instructions/skills.instructions.md](.github/instructions/skills.instructions.md)
- [.github/instructions/typescript.instructions.md](.github/instructions/typescript.instructions.md)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [e2e_playwright/AGENTS.md](e2e_playwright/AGENTS.md)
- [e2e_playwright/load_testing/README.md](e2e_playwright/load_testing/README.md)
- [frontend/AGENTS.md](frontend/AGENTS.md)
- [frontend/README.md](frontend/README.md)
- [lib/AGENTS.md](lib/AGENTS.md)
- [lib/streamlit/AGENTS.md](lib/streamlit/AGENTS.md)
- [lib/streamlit/elements/form.py](lib/streamlit/elements/form.py)
- [lib/streamlit/elements/lib/policies.py](lib/streamlit/elements/lib/policies.py)
- [lib/streamlit/errors.py](lib/streamlit/errors.py)
- [lib/streamlit/runtime/metrics_util.py](lib/streamlit/runtime/metrics_util.py)
- [lib/streamlit/runtime/state/session_state_proxy.py](lib/streamlit/runtime/state/session_state_proxy.py)
- [lib/tests/AGENTS.md](lib/tests/AGENTS.md)
- [lib/tests/streamlit/elements/element_policies_test.py](lib/tests/streamlit/elements/element_policies_test.py)
- [lib/tests/streamlit/errors_test.py](lib/tests/streamlit/errors_test.py)
- [lib/tests/streamlit/form_test.py](lib/tests/streamlit/form_test.py)
- [lib/tests/streamlit/runtime/metrics_util_test.py](lib/tests/streamlit/runtime/metrics_util_test.py)
- [lib/tests/streamlit/typing/README.md](lib/tests/streamlit/typing/README.md)
- [lib/tests/streamlit/typing/feedback_types.py](lib/tests/streamlit/typing/feedback_types.py)
- [scripts/assets/code-review-instructions.md](scripts/assets/code-review-instructions.md)
- [scripts/generate_agent_rules.py](scripts/generate_agent_rules.py)
- [scripts/get_changed_files.py](scripts/get_changed_files.py)
- [scripts/log_agent_metrics.py](scripts/log_agent_metrics.py)
- [wiki/README.md](wiki/README.md)
- [wiki/code-style-guide.md](wiki/code-style-guide.md)
- [wiki/new-feature-guide.md](wiki/new-feature-guide.md)
- [wiki/release-process.md](wiki/release-process.md)

</details>



## Purpose and Scope

This page details Streamlit's contribution workflow, maintainer guidelines, code style standards, and the architecture of the AI agent instruction system. It covers how contributor guidelines in `CONTRIBUTING.md` [CONTRIBUTING.md:1-112] interact with module-specific `AGENTS.md` files, configuration rules under `.cursor/` and `.github/instructions/`, and how code synchronization is automated via `scripts/generate_agent_rules.py`.

---

## 1. CONTRIBUTING Workflow & Maintainer Guidelines

Streamlit's open-source development follows a structured contribution lifecycle managed through `CONTRIBUTING.md` [CONTRIBUTING.md:1-112]. While external pull requests may be paused or heavily scrutinized to protect maintainer bandwidth, bug reporting, feature requests, and issue refinements remain central to project growth.

### Contribution Pathways
* **Bug Reports**: Maintained via issue templates requiring minimal reproducible examples, version data, and environment logs [CONTRIBUTING.md:16-31].
* **Feature Requests**: Processed through specific API proposals and use-case documentation [CONTRIBUTING.md:33-46].
* **AI-Assisted Contributions**: Contributors using AI coding tools bear full responsibility for the correctness, scope, testing, and maintainability of submitted changes [CONTRIBUTING.md:92-95].

```mermaid
graph TD
    A["IssueCreation"] --> B["BugReportOrFeatureRequest"]
    B --> C["MaintainerReview"]
    C --> D["LocalDevelopment"]
    D --> E["PRFinalization"]
    E --> F["AIReviewLoop"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Sources: [CONTRIBUTING.md:1-112]()*

---

## 2. Code Style Guides & Wiki Documentation

Streamlit enforces strict code style guidelines for both Python (`lib/streamlit/`) and TypeScript (`frontend/`) to preserve performance hot paths and readability.

### Python Style Standards (`lib/streamlit/AGENTS.md`)
* **FIPS Compatibility**: Direct usage of `hashlib.md5`, `sha1`, and `hashlib.new` is blocked by ruff linting rules (`TID251`). Incremental hashing must use `streamlit.util.create_fast_hasher` or `calc_hash` [.cursor/rules/python_lib.mdc:14-21].
* **Logging**: Use standard Python loggers via `get_logger(__name__)`. Avoid console spam while ensuring important API misuse or state fallbacks are appropriately logged [.cursor/rules/python_lib.mdc:23-46].
* **Metrics**: Apply `@gather_metrics` exclusively to public `st.*` APIs, never to internal utility methods [.cursor/rules/python_lib.mdc:66-69].

### TypeScript Style Standards (`frontend/AGENTS.md`)
* **Framework & Typing**: React 18, TypeScript v7 for type-checking (`tsc`), and oxlint/eslint v10 linters [.cursor/rules/typescript.mdc:9-18].
* **Performance Hot Paths**: Avoid payload copies in WebSocket/protobuf handlers (`connection/src/WebsocketConnection.tsx`), minimize full-tree traversals in delta updates (`lib/src/render-tree/`), and maintain referential stability [.cursor/rules/typescript.mdc:45-55].
* **Theming & Styling**: Strongly prefer theme properties from `useEmotionTheme()` over hardcoded values. All styled components must begin with the `Styled` prefix [.cursor/rules/typescript.mdc:56-68].

*Sources: [frontend/AGENTS.md:1-71](), [lib/streamlit/AGENTS.md:1-114](), [.cursor/rules/typescript.mdc:1-76](), [.cursor/rules/python_lib.mdc:1-114]()*

---

## 3. AI Agent Architecture, Rules & Scopes

The repository integrates native support for AI coding assistants (Cursor, Claude Code, GitHub Copilot) via instruction files and subagent configurations located in `.cursor/`, `.claude/`, and `.github/instructions/`.

### Subagents and Skills
* **`finalizing-pr`**: Executes end-to-end branch cleanups, formatting via `make autofix`, test execution via `make check`, code reviews, and automated PR synchronization [.claude/skills/finalizing-pr/SKILL.md:1-166].
* **`fixing-streamlit-ci`**: Diagnoses and resolves CI pipeline failures.
* **Embedded Skills**: Stored under `.claude/skills/` and mirrored in module directories for automated context loading.

```mermaid
graph TD
    A["AGENTS.md"] --> B["scripts/generate_agent_rules.py"]
    B --> C[".cursor/rules/"]
    B --> D[".github/instructions/"]
    B --> E[".github/copilot-instructions.md"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```
*Sources: [.github/copilot-instructions.md:1-97](), [.claude/skills/finalizing-pr/SKILL.md:1-166](), [scripts/generate_agent_rules.py:1-50]*

---

## 4. Rule Synchronization via `scripts/generate_agent_rules.py`

To prevent drift between repository agent instructions and tool-specific configuration formats, Streamlit uses a synchronization script: `scripts/generate_agent_rules.py`.

### Synchronization Mechanism
1. **Source of Truth**: Root-level and package-level `AGENTS.md` files (such as `frontend/AGENTS.md` and `lib/streamlit/AGENTS.md`) serve as the primary authoring source.
2. **Compilation Target**: Running `uv run python scripts/generate_agent_rules.py` parses these source files and automatically updates derived rule files:
   * Cursor rules under `.cursor/rules/*.mdc` [.cursor/rules/typescript.mdc:1-7]
   * Copilot instructions under `.github/copilot-instructions.md` [.github/copilot-instructions.md:1-2]
   * IDE instruction files under `.github/instructions/*.instructions.md` [.github/instructions/typescript.instructions.md:1-5]

```mermaid
graph LR
    RootSource["AGENTS.md"] --> Generator["scripts/generate_agent_rules.py"]
    Generator --> CursorTarget[".cursor/rules/*.mdc"]
    Generator --> CopilotTarget[".github/copilot-instructions.md"]
    Generator --> InstructionTarget[".github/instructions/*.instructions.md"]

    style RootSource fill:none,stroke:#000,stroke-width:2px
    style Generator fill:none,stroke:#000,stroke-width:2px
    style CursorTarget fill:none,stroke:#000,stroke-width:2px
    style CopilotTarget fill:none,stroke:#000,stroke-width:2px
    style InstructionTarget fill:none,stroke:#000,stroke-width:2px
```
*Sources: [scripts/generate_agent_rules.py:1-50](), [.cursor/rules/typescript.mdc:1-7](), [.github/copilot-instructions.md:1-2]()*

---

# Page: Build System & Monorepo

# Build System & Monorepo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [NOTICES](NOTICES)
- [e2e_playwright/st_dataframe_styler_support.py](e2e_playwright/st_dataframe_styler_support.py)
- [frontend/app/package.json](frontend/app/package.json)
- [frontend/component-lib/package.json](frontend/component-lib/package.json)
- [frontend/component-v2-lib/package.json](frontend/component-v2-lib/package.json)
- [frontend/connection/package.json](frontend/connection/package.json)
- [frontend/eslint-plugin-streamlit-custom/package.json](frontend/eslint-plugin-streamlit-custom/package.json)
- [frontend/lib/package.json](frontend/lib/package.json)
- [frontend/package.json](frontend/package.json)
- [frontend/protobuf/package.json](frontend/protobuf/package.json)
- [frontend/typescript-config/package.json](frontend/typescript-config/package.json)
- [frontend/utils/package.json](frontend/utils/package.json)
- [frontend/yarn.lock](frontend/yarn.lock)
- [lib/pyproject.toml](lib/pyproject.toml)
- [lib/streamlit/git_util.py](lib/streamlit/git_util.py)
- [lib/streamlit/runtime/caching/hashing.py](lib/streamlit/runtime/caching/hashing.py)
- [lib/tests/streamlit/git_util_test.py](lib/tests/streamlit/git_util_test.py)
- [lib/tests/streamlit/runtime/caching/hashing_test.py](lib/tests/streamlit/runtime/caching/hashing_test.py)
- [proto/streamlit/proto/BackMsg.proto](proto/streamlit/proto/BackMsg.proto)
- [proto/streamlit/proto/ForwardMsg.proto](proto/streamlit/proto/ForwardMsg.proto)
- [proto/streamlit/proto/GitInfo.proto](proto/streamlit/proto/GitInfo.proto)
- [pyproject.toml](pyproject.toml)
- [scripts/audit_frontend_licenses.py](scripts/audit_frontend_licenses.py)
- [scripts/check_license_headers.py](scripts/check_license_headers.py)
- [uv.lock](uv.lock)

</details>



This page provides an overview of Streamlit's hybrid build system architecture, which combines a Python backend package with a TypeScript/React frontend monorepo [pyproject.toml:26-34](), [frontend/package.json:5-15](). The build system orchestrates dependency management, code generation, compilation, and packaging across both ecosystems.

For detailed technical dives into specific areas, see the child pages:
- For frontend workspaces, Vite configurations, and linting/bundling, see [Frontend Workspaces & Vite Build](#2.1).
- For `uv`-based dependency management, Makefile target orchestration, and release scripts, see [Python Packaging, Make Targets & Release Scripts](#2.2).

---

## 1. Overview & Monorepo Architecture

Streamlit uses a dual-language monorepo structure that requires coordinated building of both Python and JavaScript components. The build system manages:

- **Python Package**: Core Streamlit library (`lib/streamlit/`) with backend logic [pyproject.toml:59]().
- **Frontend Monorepo**: Multiple TypeScript packages managed by Yarn workspaces [frontend/package.json:5-15]().
- **Protocol Buffers**: Shared message definitions in `proto/` compiled for both languages [Makefile:100-127]().
- **Static Asset Integration**: Frontend build artifacts from `frontend/app/build/` embedded in `lib/streamlit/static/` [Makefile:88]().

### Monorepo Structure

```mermaid
graph TB
    subgraph Root["Repository Root"]
        Makefile["Makefile"]
        ProtoDir["proto/streamlit/proto/*.proto"]
        PyProject["pyproject.toml"]
    end
    
    subgraph Frontend["frontend/ (Yarn Workspace Root)"]
        FrontendPkg["package.json"]
        
        subgraph Packages["Workspace Packages"]
            App["app/@streamlit/app"]
            Lib["lib/@streamlit/lib"]
            Connection["connection/@streamlit/connection"]
            Protobuf["protobuf/@streamlit/protobuf"]
            Utils["utils/@streamlit/utils"]
            CompV2["component-v2-lib/@streamlit/component-v2-lib"]
        end
    end
    
    subgraph Python["lib/ (Core Package)"]
        LibPyProject["lib/pyproject.toml"]
        StreamlitPkg["streamlit/"]
        StaticDir["streamlit/static/"]
        ProtoPy["streamlit/proto/*_pb2.py"]
    end
    
    Makefile -->|"make frontend"| FrontendPkg
    Makefile -->|"make protobuf"| ProtoDir
    
    ProtoDir -->|"uv run protoc"| ProtoPy
    ProtoDir -->|"yarn generate-protobuf"| Protobuf
    
    App -->|"rsync"| StaticDir
    
    App -.->|"workspace:^"| Lib
    Lib -.->|"workspace:^"| Protobuf
```

Sources: [Makefile:1-135](), [frontend/package.json:1-15](), [pyproject.toml:26-60](), [lib/pyproject.toml:1-25]()

---

## 2. Makefile Build Orchestration & Python Packaging

The [Makefile:1-849]() serves as the central build coordinator using `/bin/bash` [Makefile:17](). It handles environment initialization, protobuf compilation, dependency synchronization, and frontend bundling.

### Core Build Targets

| Target | File:Line | Purpose | Key Commands |
|--------|-----------|---------|--------------|
| `init` | [Makefile:72-75]() | Full environment setup | `python-init`, `frontend-init`, `protobuf` |
| `protobuf` | [Makefile:106-128]() | Recompile all Protos | `uv run protoc` (Python) + `yarn` (JS/TS) |
| `python-init` | [Makefile:147-170]() | Setup Python dev env | `uv sync` |
| `clean` | [Makefile:77-105]() | Wipe all build artifacts | `rm -rf lib/streamlit/static`, `node_modules`, etc. |

For deep details on `uv` dependency groups, `lib/pyproject.toml`, and release scripts in `scripts/`, see [Python Packaging, Make Targets & Release Scripts](#2.2).

Sources: [Makefile:1-170]()

---

## 3. Frontend Workspaces & Vite Build

Streamlit manages its TypeScript packages using Yarn 4 workspaces [frontend/package.json:5-15]() and leverages Vite for rapid asset bundling and compilation [frontend/lib/package.json:26]().

### Workspace Summary
- **@streamlit/app**: Main React entry point [frontend/app/package.json:2]().
- **@streamlit/lib**: Core UI component library [frontend/lib/package.json:2]().
- **@streamlit/connection**: WebSocket and API communication logic [frontend/connection/package.json:2]().
- **@streamlit/protobuf**: Generated protocol buffer types [frontend/protobuf/package.json:2]().
- **@streamlit/utils**: Shared frontend utilities [frontend/utils/package.json:2]().
- **@streamlit/component-v2-lib**: Components v2 library.

For details on Vite bundling, memory limits, and oxlint/eslint tooling, see [Frontend Workspaces & Vite Build](#2.1).

Sources: [frontend/package.json:1-94](), [frontend/lib/package.json:1-37](), [frontend/app/package.json:1-23]()

---

## 4. Code Quality & Linting

Streamlit enforces strict code quality across both the Python and TypeScript codebases via pre-commit hooks and dedicated linters [.pre-commit-config.yaml:21-125]().

| Tool | Scope | Command |
|------|-------|---------|
| **Ruff** | Python Lint/Format | `uv run ruff check` [.pre-commit-config.yaml:22-32]() |
| **Oxlint** | Frontend Lint | `yarn oxlint` [frontend/package.json:24]() |
| **Oxfmt** | Frontend Format | `yarn workspaces foreach run format` [frontend/package.json:22]() |
| **Buf** | Protobuf Lint | `yarn buf lint ../proto` [Makefile:136-141]() |

Sources: [Makefile:136-146](), [frontend/package.json:22-28](), [.pre-commit-config.yaml:21-125]()

---

# Page: Frontend Workspaces & Vite Build

# Frontend Workspaces & Vite Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [NOTICES](NOTICES)
- [e2e_playwright/st_dataframe_styler_support.py](e2e_playwright/st_dataframe_styler_support.py)
- [frontend/.oxlintrc.json](frontend/.oxlintrc.json)
- [frontend/app/package.json](frontend/app/package.json)
- [frontend/app/tsconfig.json](frontend/app/tsconfig.json)
- [frontend/app/vite-plugins/katexWoff2Only.test.ts](frontend/app/vite-plugins/katexWoff2Only.test.ts)
- [frontend/app/vite-plugins/katexWoff2Only.ts](frontend/app/vite-plugins/katexWoff2Only.ts)
- [frontend/app/vite.config.ts](frontend/app/vite.config.ts)
- [frontend/component-lib/package.json](frontend/component-lib/package.json)
- [frontend/component-v2-lib/package.json](frontend/component-v2-lib/package.json)
- [frontend/component-v2-lib/vite.config.ts](frontend/component-v2-lib/vite.config.ts)
- [frontend/connection/package.json](frontend/connection/package.json)
- [frontend/connection/src/DefaultStreamlitEndpoints.test.ts](frontend/connection/src/DefaultStreamlitEndpoints.test.ts)
- [frontend/connection/vite.config.ts](frontend/connection/vite.config.ts)
- [frontend/eslint-plugin-streamlit-custom/package.json](frontend/eslint-plugin-streamlit-custom/package.json)
- [frontend/eslint.config.mjs](frontend/eslint.config.mjs)
- [frontend/lib/package.json](frontend/lib/package.json)
- [frontend/lib/src/SessionInfo.test.ts](frontend/lib/src/SessionInfo.test.ts)
- [frontend/lib/src/components/core/Maybe/Maybe.test.tsx](frontend/lib/src/components/core/Maybe/Maybe.test.tsx)
- [frontend/lib/src/components/core/Maybe/Maybe.tsx](frontend/lib/src/components/core/Maybe/Maybe.tsx)
- [frontend/lib/src/components/widgets/BidiComponent/utils/idBuilder.test.tsx](frontend/lib/src/components/widgets/BidiComponent/utils/idBuilder.test.tsx)
- [frontend/lib/src/components/widgets/DataFrame/menus/ButtonActionMenu.tsx](frontend/lib/src/components/widgets/DataFrame/menus/ButtonActionMenu.tsx)
- [frontend/lib/src/components/widgets/DataFrame/menus/ColumnMenu.test.tsx](frontend/lib/src/components/widgets/DataFrame/menus/ColumnMenu.test.tsx)
- [frontend/lib/src/components/widgets/DataFrame/menus/ColumnMenu.tsx](frontend/lib/src/components/widgets/DataFrame/menus/ColumnMenu.tsx)
- [frontend/lib/src/components/widgets/DataFrame/menus/FormattingMenu.test.tsx](frontend/lib/src/components/widgets/DataFrame/menus/FormattingMenu.test.tsx)
- [frontend/lib/src/components/widgets/DataFrame/menus/FormattingMenu.tsx](frontend/lib/src/components/widgets/DataFrame/menus/FormattingMenu.tsx)
- [frontend/lib/src/components/widgets/DataFrame/menus/StatisticsMenu.test.tsx](frontend/lib/src/components/widgets/DataFrame/menus/StatisticsMenu.test.tsx)
- [frontend/lib/src/components/widgets/DataFrame/menus/StatisticsMenu.tsx](frontend/lib/src/components/widgets/DataFrame/menus/StatisticsMenu.tsx)
- [frontend/lib/src/components/widgets/DataFrame/menus/styled-components.ts](frontend/lib/src/components/widgets/DataFrame/menus/styled-components.ts)
- [frontend/lib/src/hooks/useHoverSubmenu.ts](frontend/lib/src/hooks/useHoverSubmenu.ts)
- [frontend/lib/src/hooks/useScrollAnimation.ts](frontend/lib/src/hooks/useScrollAnimation.ts)
- [frontend/lib/src/hooks/useScrollToBottom.ts](frontend/lib/src/hooks/useScrollToBottom.ts)
- [frontend/lib/src/hooks/useStateRef.ts](frontend/lib/src/hooks/useStateRef.ts)
- [frontend/lib/src/util/formatNumber.test.ts](frontend/lib/src/util/formatNumber.test.ts)
- [frontend/lib/src/vendor/sprintf.js/sprintfjs.test.ts](frontend/lib/src/vendor/sprintf.js/sprintfjs.test.ts)
- [frontend/lib/tsconfig.json](frontend/lib/tsconfig.json)
- [frontend/lib/vite.config.ts](frontend/lib/vite.config.ts)
- [frontend/package.json](frontend/package.json)
- [frontend/protobuf/package.json](frontend/protobuf/package.json)
- [frontend/typescript-config/base.tsconfig.json](frontend/typescript-config/base.tsconfig.json)
- [frontend/typescript-config/package.json](frontend/typescript-config/package.json)
- [frontend/utils/package.json](frontend/utils/package.json)
- [frontend/utils/vite.config.ts](frontend/utils/vite.config.ts)
- [frontend/yarn.lock](frontend/yarn.lock)
- [lib/pyproject.toml](lib/pyproject.toml)
- [pyproject.toml](pyproject.toml)
- [scripts/audit_frontend_licenses.py](scripts/audit_frontend_licenses.py)
- [scripts/check_license_headers.py](scripts/check_license_headers.py)
- [uv.lock](uv.lock)

</details>



### Purpose and Scope
This document details the frontend monorepo architecture of Streamlit, managed via Yarn 4 workspaces under the `frontend/` directory. It covers the specific responsibilities of each workspace package (`app`, `lib`, `connection`, `utils`, `protobuf`, `component-lib`, `component-v2-lib`), the Vite build configurations and bundling strategies, and the linting/formatting toolchain comprising `oxlint`, `oxfmt`, and custom ESLint rules.

---

## 1. Yarn 4 Workspace Monorepo Layout

The Streamlit frontend is structured as a multi-package monorepo using Yarn 4 workspaces [frontend/package.json:5-15](). Cross-package dependencies are linked internally via workspace protocols (e.g., `"workspace:^"`), allowing modular development while compiling into optimized distribution targets.

The following table summarizes the frontend workspaces:

| Workspace Name | Path | Description |
| :--- | :--- | :--- |
| `@streamlit/app` | `frontend/app/` | Main React application entrypoint, view router, and top-level DOM root [frontend/package.json:6]() |
| `@streamlit/lib` | `frontend/lib/` | Core Streamlit UI components, hooks, state managers, and widget implementations [frontend/package.json:11]() |
| `@streamlit/connection` | `frontend/connection/` | WebSocket connection management, streaming endpoints, and network transport [frontend/package.json:9]() |
| `@streamlit/utils` | `frontend/utils/` | Shared utility functions, logger wrappers, and base helpers [frontend/package.json:14]() |
| `@streamlit/protobuf` | `frontend/protobuf/` | Compiled Protocol Buffer definitions and TypeScript interfaces [frontend/package.json:12]() |
| `@streamlit/component-lib` | `frontend/component-lib/` | Component API v1 support for custom third-party components [frontend/package.json:7]() |
| `@streamlit/component-v2-lib` | `frontend/component-v2-lib/` | Component API v2 (`BidiComponent`) implementation [frontend/package.json:8]() |
| `eslint-plugin-streamlit-custom` | `frontend/eslint-plugin-streamlit-custom/` | Custom linting rules enforced across frontend packages [frontend/package.json:10]() |
| `typescript-config` | `frontend/typescript-config/` | Shared TypeScript compiler configurations (`base.tsconfig.json`) [frontend/package.json:13]() |

### Monorepo Dependency Flow

```mermaid
graph TD
  App["@streamlit/app"] --> Lib["@streamlit/lib"]
  App --> Connection["@streamlit/connection"]
  App --> Utils["@streamlit/utils"]
  App --> Proto["@streamlit/protobuf"]
  
  Lib --> Connection
  Lib --> Utils
  Lib --> Proto
  Lib --> CompV2["@streamlit/component-v2-lib"]
  
  Connection --> Proto
  Connection --> Utils
  
  subgraph "Workspace Consumers"
    App
  end
  subgraph "Shared Core Libraries"
    Lib
    Connection
    Utils
    Proto
    CompV2
  end
```
*Sources: [frontend/package.json:5-15](), [frontend/lib/package.json:38-74](), [frontend/app/package.json:33-36]()*

---

## 2. Vite Build Configurations & Asset Bundling

Each library workspace uses Vite to compile source TypeScript files into consumable CommonJS, ES module, and UMD targets. The main application (`@streamlit/app`) utilizes Vite as both its local development server [frontend/app/package.json:9]() and its production bundler [frontend/app/package.json:10]().

### Library Package Compilation (`@streamlit/lib`)
The `@streamlit/lib` package [frontend/lib/package.json:6-18]() exposes multiple module formats to support downstream consumption:
- **ES Modules (`import`)**: `./dist/streamlit-lib.es.js` [frontend/lib/package.json:14]()
- **CommonJS (`require`)**: `./dist/streamlit-lib.cjs.js` [frontend/lib/package.json:15]()
- **UMD / Browser Bundle**: `./dist/streamlit-lib.umd.js` [frontend/lib/package.json:16]()
- **Type Declarations**: `./dist/index.d.ts` [frontend/lib/package.json:13]()

The build script invokes `vite build` under an elevated memory limit (`--max_old_space_size=8192`) to handle heavy dependencies like Apache Arrow, Deck.gl, and Plotly [frontend/lib/package.json:26]().

### Application Bundling (`@streamlit/app`)
`@streamlit/app` bundles the entire user-facing interface into static assets served by the Python backend's Tornado/Starlette server. 
- **Development Start**: `vite` [frontend/app/package.json:9]() starts the local hot-reloading dev server.
- **Production Build**: `vite build` aggregates all code chunks and assets into output directories [frontend/app/package.json:10]().
- **Profiler Build**: `buildWithProfiler` sets `IS_PROFILER_BUILD=1` to inject React profiling hooks [frontend/app/package.json:11]().

### Build System Architecture

```mermaid
graph TD
  SourceTS["TypeScript Source Files \n src/index.ts"] --> ViteCompiler["Vite Build Engine \n vite build"]
  
  ViteCompiler --> ESM["ES Modules \n dist/streamlit-lib.es.js"]
  ViteCompiler --> CJS["CommonJS \n dist/streamlit-lib.cjs.js"]
  ViteCompiler --> UMD["UMD Browser \n dist/streamlit-lib.umd.js"]
  ViteCompiler --> DTS["Type Definitions \n dist/index.d.ts"]
  
  subgraph "@streamlit/lib Package"
    SourceTS
    ViteCompiler
    ESM
    CJS
    UMD
    DTS
  end
```
*Sources: [frontend/lib/package.json:6-27](), [frontend/lib/vite.config.ts](), [frontend/app/vite.config.ts]()*

---

## 3. Linting, Formatting, and Quality Tooling

Streamlit enforces strict code style guidelines via an integrated suite of linters and formatters executed through Yarn workspaces and pre-commit hooks.

### Oxlint and Oxfmt Integration
- **`oxlint`**: High-performance Rust-based linter configured via `frontend/.oxlintrc.json` [frontend/package.json:24-25](). It scans all workspace `src` directories for anti-patterns and blocks commits or builds if warnings or errors are reported (`--deny-warnings`).
- **`oxfmt`**: Fast formatter configured via `frontend/.oxfmtrc.json` ensuring consistent code layout across JavaScript, TypeScript, JSX, and TSX files [frontend/lib/package.json:33-34]().

### Pre-commit Hook Orchestration
Pre-commit hooks [/.pre-commit-config.yaml:40-60]() coordinate subdirectory executions using helper scripts like `./scripts/run_in_subdirectory.py`:

```mermaid
graph TD
  GitCommit["git commit"] --> PreCommit["pre-commit engine"]
  
  PreCommit --> OxlintHook["Oxlint Frontend \n oxlint-frontend"]
  PreCommit --> OxfmtHook["Oxfmt Frontend \n oxfmt-frontend"]
  PreCommit --> BufLint["Buf Proto Lint \n proto-lint"]
  
  OxlintHook --> CheckFiles["frontend/*/src/**/*.{js,ts,jsx,tsx}"]
  OxfmtHook --> FormatFiles["frontend/*/src/**/*.{js,ts,jsx,tsx}"]
  BufLint --> ProtoFiles["proto/**/*.proto"]
  
  CheckFiles --> PassFail{"Pass/Fail"}
  FormatFiles --> PassFail
  ProtoFiles --> PassFail
```
*Sources: [/.pre-commit-config.yaml:40-124](), [frontend/package.json:24-29]*

---

# Page: Python Packaging, Make Targets & Release Scripts

# Python Packaging, Make Targets & Release Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/discovering-make-commands/SKILL.md](.claude/skills/discovering-make-commands/SKILL.md)
- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [NOTICES](NOTICES)
- [e2e_playwright/st_dataframe_styler_support.py](e2e_playwright/st_dataframe_styler_support.py)
- [frontend/app/package.json](frontend/app/package.json)
- [frontend/component-lib/package.json](frontend/component-lib/package.json)
- [frontend/component-v2-lib/package.json](frontend/component-v2-lib/package.json)
- [frontend/connection/package.json](frontend/connection/package.json)
- [frontend/eslint-plugin-streamlit-custom/package.json](frontend/eslint-plugin-streamlit-custom/package.json)
- [frontend/lib/package.json](frontend/lib/package.json)
- [frontend/package.json](frontend/package.json)
- [frontend/protobuf/package.json](frontend/protobuf/package.json)
- [frontend/typescript-config/package.json](frontend/typescript-config/package.json)
- [frontend/utils/package.json](frontend/utils/package.json)
- [frontend/yarn.lock](frontend/yarn.lock)
- [lib/pyproject.toml](lib/pyproject.toml)
- [lib/streamlit/emojis.py](lib/streamlit/emojis.py)
- [lib/streamlit/git_util.py](lib/streamlit/git_util.py)
- [lib/streamlit/runtime/caching/hashing.py](lib/streamlit/runtime/caching/hashing.py)
- [lib/streamlit/version.py](lib/streamlit/version.py)
- [lib/tests/scripts/__init__.py](lib/tests/scripts/__init__.py)
- [lib/tests/scripts/update_emojis_test.py](lib/tests/scripts/update_emojis_test.py)
- [lib/tests/scripts/update_name_test.py](lib/tests/scripts/update_name_test.py)
- [lib/tests/streamlit/git_util_test.py](lib/tests/streamlit/git_util_test.py)
- [lib/tests/streamlit/runtime/caching/hashing_test.py](lib/tests/streamlit/runtime/caching/hashing_test.py)
- [proto/streamlit/proto/BackMsg.proto](proto/streamlit/proto/BackMsg.proto)
- [proto/streamlit/proto/ForwardMsg.proto](proto/streamlit/proto/ForwardMsg.proto)
- [proto/streamlit/proto/GitInfo.proto](proto/streamlit/proto/GitInfo.proto)
- [pyproject.toml](pyproject.toml)
- [scripts/audit_frontend_licenses.py](scripts/audit_frontend_licenses.py)
- [scripts/check_license_headers.py](scripts/check_license_headers.py)
- [scripts/cli_regression_tests.py](scripts/cli_regression_tests.py)
- [scripts/cli_smoke_tests.py](scripts/cli_smoke_tests.py)
- [scripts/create_release.py](scripts/create_release.py)
- [scripts/get_release_branch.py](scripts/get_release_branch.py)
- [scripts/pypi_nightly_create_tag.py](scripts/pypi_nightly_create_tag.py)
- [scripts/slack_notifications.py](scripts/slack_notifications.py)
- [scripts/update_e2e_snapshots.py](scripts/update_e2e_snapshots.py)
- [scripts/update_emojis.py](scripts/update_emojis.py)
- [scripts/update_material_icon_font_and_names.py](scripts/update_material_icon_font_and_names.py)
- [scripts/update_name.py](scripts/update_name.py)
- [scripts/update_version.py](scripts/update_version.py)
- [uv.lock](uv.lock)

</details>



This page details Streamlit's Python packaging infrastructure, `uv`-based dependency management, orchestration via the root `Makefile`, protobuf generation pipelines, and release automation scripts housed in `scripts/`.

---

## 1. Python Packaging & Dependency Management (`uv`)

Streamlit adopts a split packaging configuration using modern PEP standards. The repository root contains a development-focused `pyproject.toml`, while the core installable library metadata and runtime contracts reside in `lib/pyproject.toml`. Dependency resolution and environment synchronization are managed via `uv`.

### Root and Library Manifest Separation

The root `pyproject.toml` defines the development environment, tool configurations (such as `ruff`, `mypy`, and `ty`), and PEP 735 dependency groups [pyproject.toml:18-81](). It declares a development meta-package (`streamlit-dev`) and maps the core package source as an editable dependency [pyproject.toml:26-60]().

```toml
[project]
name = "streamlit-dev"
version = "0.0.0"
dependencies = ["streamlit"]

[tool.uv.sources]
streamlit = { path = "lib", editable = true }
```
*[pyproject.toml:26-60]()*

The published package constraints, runtime dependencies, and optional extras (such as `auth`, `charts`, `pdf`, `performance`) are declared independently inside `lib/pyproject.toml`.

### Dependency Groups and Lock Graph

`uv.lock` acts as the single source of truth for exact dependency versions. Development environments are synchronized using dependency groups defined in the root manifest:
- **`automation`**: Lightweight dependencies (`packaging`, `requests`, `semver`) used by release and CI scripts [pyproject.toml:81-88]().
- **`test`**: Testing infrastructure (`pytest`, `hypothesis`, `parameterized`, Playwright) [pyproject.toml:126-160]().
- **`dev`**: Toolchains including static analyzers and type checkers (`ruff`, `mypy`, `ty`, `mypy-protobuf`) [pyproject.toml:91-124]().

```mermaid
graph TD
    Root["pyproject.toml"] -->|Defines Groups| Groups["Dependency Groups"]
    Groups -->|automation| AutoPkg["packaging, requests, semver"]
    Groups -->|test| TestPkg["pytest, hypothesis, playwright"]
    Groups -->|dev| DevPkg["ruff, mypy, ty"]
    Root -->|Sources Map| Lib["lib/ (editable streamlit)"]
    Lib -->|Generates| Lock["uv.lock"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 1: `uv` Dependency Management and Source Mapping.*

**Sources:** `pyproject.toml`, `uv.lock`

---

## 2. Makefile Orchestration & Targets

The root `Makefile` standardizes build, initialization, cleaning, and linting tasks across the monorepo [Makefile:1-170](). It relies on Bash features and coordinates both Python and Node.js (Yarn) workflows [Makefile:15-17]().

### Core Make Targets

| Target | Description | Key Actions |
| :--- | :--- | :--- |
| `make all` | Full setup | Runs `init` and builds frontend [Makefile:52-54](). |
| `make all-dev` | Developer setup | Runs `init`, installs `pre-commit`, clones `agent-wiki` [Makefile:56-64](). |
| `make init` | Environment bootstrap | Invokes `python-init`, `frontend-init`, and `protobuf` [Makefile:72-74](). |
| `make clean` | Purge generated artifacts | Cleans build dirs, `.pyc` files, `__pycache__`, proto stubs, and node modules [Makefile:77-105](). |
| `make protobuf` | Compile protocol buffers | Validates `protoc` version, runs Python/Mypy compilation, triggers Yarn protobuf script [Makefile:106-135](). |
| `make python-init` | Python setup | Validates `uv`, runs `uv sync` based on `PYTHON_DEPENDENCY_GROUP` [Makefile:147-170](). |

### Protobuf Generation Pipeline

The `protobuf` target validates that `protoc` meets or exceeds `MIN_PROTOC_VERSION` (3.20) [Makefile:35-122](). It then compiles definitions from `proto/streamlit/proto/` into Python modules and type stubs inside `lib/` [Makefile:123-127](). Finally, it invokes the frontend workspace script via Yarn to generate TypeScript/JavaScript bindings [Makefile:129-134]().

```mermaid
graph TD
    ProtoSource["proto/streamlit/proto/*.proto"] -->|protoc --python_out --mypy_out| PyStubs["lib/streamlit/proto/*_pb2.py*"]
    ProtoSource -->|Yarn workspace @streamlit/protobuf| TSStubs["frontend/protobuf/proto.js"]
    MakefileTarget["make protobuf"] -->|Validates Version >= 3.20| ProtoSource

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 2: Protobuf Compilation Data Flow.*

**Sources:** `Makefile`, `.pre-commit-config.yaml`

---

## 3. Release Automation & Versioning Scripts

The `scripts/` directory hosts automation scripts responsible for version increments, release branching, GitHub releases, and environment checks.

### Key Release and Versioning Scripts

- **`scripts/update_version.py`**: Programmatically updates version strings across project configuration files (`lib/streamlit/version.py`, manifest files).
- **`scripts/create_release.py`**: Orchestrates release creation workflows, tag verification, and deployment artifact verification.
- **`scripts/get_release_branch.py`**: Determines current release branch nomenclature and checks out appropriate targets for CI pipelines.
- **`scripts/check_license_headers.py`**: Enforces copyright and Apache-2.0 license headers across source files during pre-commit execution [.pre-commit-config.yaml:78-83]().

```mermaid
sequenceDiagram
    participant Dev as "Developer / CI"
    participant Make as "Makefile"
    participant Script as "scripts/update_version.py"
    participant VersionFile as "lib/streamlit/version.py"

    Dev->>Make: make release / update version
    Make->>Script: python scripts/update_version.py
    Script->>VersionFile: Parse & write new version string
    Script-->>Make: Version updated successfully
    Make-->>Dev: Ready for commit/tagging
```
*Figure 3: Version Update Sequence.*

**Sources:** `lib/streamlit/version.py`, `scripts/update_version.py`, `scripts/create_release.py`, `scripts/get_release_branch.py`

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/__snapshots__/linux/st_markdown_test/st_markdown-unsafe_allow_html_with_help[webkit].png](e2e_playwright/__snapshots__/linux/st_markdown_test/st_markdown-unsafe_allow_html_with_help[webkit].png)
- [e2e_playwright/asgi_app.py](e2e_playwright/asgi_app.py)
- [e2e_playwright/asgi_app_test.py](e2e_playwright/asgi_app_test.py)
- [e2e_playwright/hello_app_test.py](e2e_playwright/hello_app_test.py)
- [e2e_playwright/mega_tester_app.py](e2e_playwright/mega_tester_app.py)
- [e2e_playwright/mega_tester_app_test.py](e2e_playwright/mega_tester_app_test.py)
- [e2e_playwright/st_app_advanced.py](e2e_playwright/st_app_advanced.py)
- [e2e_playwright/st_app_advanced_script.py](e2e_playwright/st_app_advanced_script.py)
- [e2e_playwright/st_app_advanced_test.py](e2e_playwright/st_app_advanced_test.py)
- [frontend/app/src/App.test.tsx](frontend/app/src/App.test.tsx)
- [frontend/app/src/App.tsx](frontend/app/src/App.tsx)
- [frontend/app/src/components/AppView/AppView.test.tsx](frontend/app/src/components/AppView/AppView.test.tsx)
- [frontend/app/src/components/AppView/AppView.tsx](frontend/app/src/components/AppView/AppView.tsx)
- [frontend/app/src/components/AppView/styled-components.ts](frontend/app/src/components/AppView/styled-components.ts)
- [frontend/app/src/components/Sidebar/Sidebar.test.tsx](frontend/app/src/components/Sidebar/Sidebar.test.tsx)
- [frontend/app/src/components/Sidebar/Sidebar.tsx](frontend/app/src/components/Sidebar/Sidebar.tsx)
- [frontend/app/src/components/Sidebar/styled-components.ts](frontend/app/src/components/Sidebar/styled-components.ts)
- [frontend/app/src/components/Sidebar/utils.test.ts](frontend/app/src/components/Sidebar/utils.test.ts)
- [frontend/app/src/components/Sidebar/utils.ts](frontend/app/src/components/Sidebar/utils.ts)
- [frontend/app/src/components/StreamlitContextProvider.tsx](frontend/app/src/components/StreamlitContextProvider.tsx)
- [frontend/lib/src/components/core/SidebarConfigContext.tsx](frontend/lib/src/components/core/SidebarConfigContext.tsx)
- [frontend/lib/src/components/elements/Markdown/Markdown.test.tsx](frontend/lib/src/components/elements/Markdown/Markdown.test.tsx)
- [frontend/lib/src/components/elements/Markdown/Markdown.tsx](frontend/lib/src/components/elements/Markdown/Markdown.tsx)
- [frontend/lib/src/hostComm/HostCommunicationManager.test.tsx](frontend/lib/src/hostComm/HostCommunicationManager.test.tsx)
- [frontend/lib/src/hostComm/HostCommunicationManager.tsx](frontend/lib/src/hostComm/HostCommunicationManager.tsx)
- [frontend/lib/src/hostComm/types.ts](frontend/lib/src/hostComm/types.ts)
- [frontend/lib/src/index.ts](frontend/lib/src/index.ts)
- [frontend/lib/src/test_util.tsx](frontend/lib/src/test_util.tsx)
- [frontend/lib/src/theme/primitives/sizes.ts](frontend/lib/src/theme/primitives/sizes.ts)
- [frontend/lib/src/util/utils.test.ts](frontend/lib/src/util/utils.test.ts)
- [frontend/lib/src/util/utils.ts](frontend/lib/src/util/utils.ts)
- [lib/streamlit/__init__.py](lib/streamlit/__init__.py)
- [lib/streamlit/cursor.py](lib/streamlit/cursor.py)
- [lib/streamlit/delta_generator.py](lib/streamlit/delta_generator.py)
- [lib/streamlit/elements/alert.py](lib/streamlit/elements/alert.py)
- [lib/streamlit/elements/heading.py](lib/streamlit/elements/heading.py)
- [lib/streamlit/elements/json.py](lib/streamlit/elements/json.py)
- [lib/streamlit/elements/markdown.py](lib/streamlit/elements/markdown.py)
- [lib/streamlit/elements/progress.py](lib/streamlit/elements/progress.py)
- [lib/streamlit/elements/spinner.py](lib/streamlit/elements/spinner.py)
- [lib/streamlit/elements/text.py](lib/streamlit/elements/text.py)
- [lib/streamlit/elements/write.py](lib/streamlit/elements/write.py)
- [lib/streamlit/logger.py](lib/streamlit/logger.py)
- [lib/streamlit/runtime/runtime.py](lib/streamlit/runtime/runtime.py)
- [lib/streamlit/runtime/session_manager.py](lib/streamlit/runtime/session_manager.py)
- [lib/streamlit/runtime/stats.py](lib/streamlit/runtime/stats.py)
- [lib/streamlit/runtime/websocket_session_manager.py](lib/streamlit/runtime/websocket_session_manager.py)
- [lib/streamlit/starlette.py](lib/streamlit/starlette.py)
- [lib/streamlit/string_util.py](lib/streamlit/string_util.py)
- [lib/streamlit/type_util.py](lib/streamlit/type_util.py)
- [lib/streamlit/web/server/app_discovery.py](lib/streamlit/web/server/app_discovery.py)
- [lib/streamlit/web/server/component_file_utils.py](lib/streamlit/web/server/component_file_utils.py)
- [lib/streamlit/web/server/server.py](lib/streamlit/web/server/server.py)
- [lib/streamlit/web/server/server_util.py](lib/streamlit/web/server/server_util.py)
- [lib/streamlit/web/server/starlette/starlette_app.py](lib/streamlit/web/server/starlette/starlette_app.py)
- [lib/streamlit/web/server/starlette/starlette_routes.py](lib/streamlit/web/server/starlette/starlette_routes.py)
- [lib/streamlit/web/server/starlette/starlette_server.py](lib/streamlit/web/server/starlette/starlette_server.py)
- [lib/streamlit/web/server/starlette/starlette_static_routes.py](lib/streamlit/web/server/starlette/starlette_static_routes.py)
- [lib/streamlit/web/server/starlette/starlette_websocket.py](lib/streamlit/web/server/starlette/starlette_websocket.py)
- [lib/tests/streamlit/cursor_test.py](lib/tests/streamlit/cursor_test.py)
- [lib/tests/streamlit/delta_generator_test.py](lib/tests/streamlit/delta_generator_test.py)
- [lib/tests/streamlit/elements/alert_test.py](lib/tests/streamlit/elements/alert_test.py)
- [lib/tests/streamlit/elements/heading_test.py](lib/tests/streamlit/elements/heading_test.py)
- [lib/tests/streamlit/elements/markdown_test.py](lib/tests/streamlit/elements/markdown_test.py)
- [lib/tests/streamlit/elements/progress_test.py](lib/tests/streamlit/elements/progress_test.py)
- [lib/tests/streamlit/logger_test.py](lib/tests/streamlit/logger_test.py)
- [lib/tests/streamlit/runtime/runtime_test.py](lib/tests/streamlit/runtime/runtime_test.py)
- [lib/tests/streamlit/runtime/runtime_test_case.py](lib/tests/streamlit/runtime/runtime_test_case.py)
- [lib/tests/streamlit/runtime/runtime_threading_test.py](lib/tests/streamlit/runtime/runtime_threading_test.py)
- [lib/tests/streamlit/runtime/stats_test.py](lib/tests/streamlit/runtime/stats_test.py)
- [lib/tests/streamlit/runtime/websocket_session_manager_test.py](lib/tests/streamlit/runtime/websocket_session_manager_test.py)
- [lib/tests/streamlit/spinner_test.py](lib/tests/streamlit/spinner_test.py)
- [lib/tests/streamlit/streamlit_test.py](lib/tests/streamlit/streamlit_test.py)
- [lib/tests/streamlit/string_util_test.py](lib/tests/streamlit/string_util_test.py)
- [lib/tests/streamlit/type_util_test.py](lib/tests/streamlit/type_util_test.py)
- [lib/tests/streamlit/typing/app_types.py](lib/tests/streamlit/typing/app_types.py)
- [lib/tests/streamlit/web/server/component_file_utils_test.py](lib/tests/streamlit/web/server/component_file_utils_test.py)
- [lib/tests/streamlit/web/server/server_util_test.py](lib/tests/streamlit/web/server/server_util_test.py)
- [lib/tests/streamlit/web/server/starlette/starlette_app_test.py](lib/tests/streamlit/web/server/starlette/starlette_app_test.py)
- [lib/tests/streamlit/web/server/starlette/starlette_routes_test.py](lib/tests/streamlit/web/server/starlette/starlette_routes_test.py)
- [lib/tests/streamlit/web/server/starlette/starlette_server_test.py](lib/tests/streamlit/web/server/starlette/starlette_server_test.py)
- [lib/tests/streamlit/web/server/starlette/starlette_static_routes_test.py](lib/tests/streamlit/web/server/starlette/starlette_static_routes_test.py)
- [lib/tests/streamlit/web/server/starlette/starlette_websocket_test.py](lib/tests/streamlit/web/server/starlette/starlette_websocket_test.py)
- [lib/tests/streamlit/write_test.py](lib/tests/streamlit/write_test.py)
- [proto/streamlit/proto/Progress.proto](proto/streamlit/proto/Progress.proto)

</details>



This page provides a high-level overview of Streamlit's core architecture, outlining how frontend React components and the Python backend interact to execute user scripts and render UI elements. 

For deep dives into each subsystem, refer to the child pages:
- Frontend implementation: [Frontend Architecture](#3.1)
- Backend API & element creation: [Backend API & DeltaGenerator](#3.2)
- Script execution mechanics: [Script Execution & Runtime](#3.3)
- Web server & transport layer: [Web Server & Communication](#3.4)

## System Overview & Major Subsystems

Streamlit uses a client-server model where user scripts run in a dedicated Python backend runtime, and UI updates are streamed via WebSockets to a React-based frontend application. 

The architecture is divided into four main layers, mapped below to their respective code entities:

```mermaid
graph TB
    subgraph "Frontend Code Space"
        App["App<br/>(frontend/app/src/App.tsx)"]
        ConnMgr["ConnectionManager<br/>(ConnectionManager.ts)"]
    end

    subgraph "Communication Space"
        WSHandler["BrowserWebSocketHandler<br/>(browser_websocket_handler.py)"]
    end

    subgraph "Backend Code Space"
        Server["Server<br/>(lib/streamlit/web/server/server.py)"]
        Runtime["Runtime<br/>(lib/streamlit/runtime/runtime.py)"]
        AppSession["AppSession<br/>(app_session.py)"]
        ScriptRunner["ScriptRunner<br/>(script_runner.py)"]
    end

    App -->|"connects via"| ConnMgr
    ConnMgr -->|"establishes WebSocket"| WSHandler
    WSHandler -->|"managed by"| Server
    Server -->|"initializes"| Runtime
    Runtime -->|"creates sessions"| AppSession
    AppSession -->|"runs script via"| ScriptRunner
```
Sources:
- [frontend/app/src/App.tsx:1-25]()
- [lib/streamlit/web/server/server.py:51-76]()
- [lib/streamlit/runtime/runtime.py:162-240]()

## 1. Frontend Architecture
The frontend is a single-page React application located in `frontend/app/src/App.tsx` and `frontend/lib/src/`. It manages connection state, parses incoming Protocol Buffer messages (`ForwardMsg`), builds the virtual render tree (`AppRoot`), and dispatches user interactions back to the server via `BackMsg`.

For full details, see [Frontend Architecture](#3.1).
Sources:
- [frontend/app/src/App.tsx:1-127]()
- [frontend/lib/src/index.ts:1-35]()

## 2. Backend API & DeltaGenerator
User scripts interact with Streamlit via the `streamlit` package (`lib/streamlit/__init__.py`), utilizing `DeltaGenerator` (`lib/streamlit/delta_generator.py`) to construct UI elements like `st.markdown`, `st.button`, and layout containers. These commands serialize updates into Protocol Buffer deltas.

For full details, see [Backend API & DeltaGenerator](#3.2).
Sources:
- [lib/streamlit/__init__.py:75-116]()
- [lib/streamlit/delta_generator.py:34-114]()

## 3. Script Execution & Runtime
The execution lifecycle is managed by `AppSession` and executed in isolated threads via `ScriptRunner`. This subsystem handles script reruns, fragment execution (`@st.fragment`), dialog contexts, and execution control (`st.stop`, `st.rerun`).

For full details, see [Script Execution & Runtime](#3.3).
Sources:
- [lib/streamlit/runtime/runtime.py:162-240]()

## 4. Web Server & Communication
Streamlit uses a Starlette/Uvicorn server setup (`lib/streamlit/web/server/server.py`) to serve static assets, handle HTTP endpoints, and manage bi-directional WebSocket streams for real-time delta transmission and event routing.

For full details, see [Web Server & Communication](#3.4).
Sources:
- [lib/streamlit/web/server/server.py:51-126]()

## Communication Protocol (`ForwardMsg` & `BackMsg`)
Communication between client and server relies entirely on Protocol Buffers. `ForwardMsg` carries initialization payloads, delta updates, and execution status from backend to frontend. Conversely, `BackMsg` transmits user interactions, widget state changes, and file upload triggers from frontend to backend.

```mermaid
graph LR
    subgraph "Backend Entity Space"
        DeltaGen["DeltaGenerator<br/>(delta_generator.py)"]
        Queue["ForwardMsgQueue<br/>(forward_msg_queue.py)"]
    end

    subgraph "Transport"
        WS["BrowserWebSocketHandler<br/>(browser_websocket_handler.py)"]
    end

    subgraph "Frontend Entity Space"
        AppComp["App<br/>(App.tsx)"]
        WidgetMgr["WidgetStateManager<br/>(WidgetStateManager.ts)"]
    end

    DeltaGen -->|"enqueues ForwardMsg"| Queue
    Queue -->|"flushes via WebSocket"| WS
    WS -->|"renders in"| AppComp
    AppComp -->|"sends BackMsg"| WidgetMgr
    WidgetMgr -->|"triggers rerun"| WS
```
Sources:
- [lib/streamlit/delta_generator.py:115-125]()
- [frontend/app/src/App.tsx:128-160]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/hello_app_test.py](e2e_playwright/hello_app_test.py)
- [e2e_playwright/st_spinner.py](e2e_playwright/st_spinner.py)
- [e2e_playwright/st_spinner_test.py](e2e_playwright/st_spinner_test.py)
- [frontend/app/src/App.test.tsx](frontend/app/src/App.test.tsx)
- [frontend/app/src/App.tsx](frontend/app/src/App.tsx)
- [frontend/app/src/ThemedApp.test.tsx](frontend/app/src/ThemedApp.test.tsx)
- [frontend/app/src/ThemedApp.tsx](frontend/app/src/ThemedApp.tsx)
- [frontend/app/src/components/AppView/AppView.test.tsx](frontend/app/src/components/AppView/AppView.test.tsx)
- [frontend/app/src/components/AppView/AppView.tsx](frontend/app/src/components/AppView/AppView.tsx)
- [frontend/app/src/components/AppView/styled-components.ts](frontend/app/src/components/AppView/styled-components.ts)
- [frontend/app/src/components/Sidebar/Sidebar.test.tsx](frontend/app/src/components/Sidebar/Sidebar.test.tsx)
- [frontend/app/src/components/Sidebar/Sidebar.tsx](frontend/app/src/components/Sidebar/Sidebar.tsx)
- [frontend/app/src/components/Sidebar/styled-components.ts](frontend/app/src/components/Sidebar/styled-components.ts)
- [frontend/app/src/components/Sidebar/utils.test.ts](frontend/app/src/components/Sidebar/utils.test.ts)
- [frontend/app/src/components/Sidebar/utils.ts](frontend/app/src/components/Sidebar/utils.ts)
- [frontend/app/src/components/StreamlitContextProvider.tsx](frontend/app/src/components/StreamlitContextProvider.tsx)
- [frontend/app/src/components/StreamlitDialog/StreamlitDialog.test.tsx](frontend/app/src/components/StreamlitDialog/StreamlitDialog.test.tsx)
- [frontend/app/src/components/StreamlitDialog/StreamlitDialog.tsx](frontend/app/src/components/StreamlitDialog/StreamlitDialog.tsx)
- [frontend/app/src/components/StreamlitDialog/styled-components.ts](frontend/app/src/components/StreamlitDialog/styled-components.ts)
- [frontend/app/src/styled-components.ts](frontend/app/src/styled-components.ts)
- [frontend/app/src/util/hostConfigHelpers.test.ts](frontend/app/src/util/hostConfigHelpers.test.ts)
- [frontend/app/src/util/hostConfigHelpers.ts](frontend/app/src/util/hostConfigHelpers.ts)
- [frontend/app/src/util/useThemeManager.test.ts](frontend/app/src/util/useThemeManager.test.ts)
- [frontend/app/src/util/useThemeManager.ts](frontend/app/src/util/useThemeManager.ts)
- [frontend/connection/src/ConnectionManager.ts](frontend/connection/src/ConnectionManager.ts)
- [frontend/connection/src/DoInitPings.tsx](frontend/connection/src/DoInitPings.tsx)
- [frontend/connection/src/WebsocketConnection.test.tsx](frontend/connection/src/WebsocketConnection.test.tsx)
- [frontend/connection/src/WebsocketConnection.tsx](frontend/connection/src/WebsocketConnection.tsx)
- [frontend/connection/src/constants.ts](frontend/connection/src/constants.ts)
- [frontend/connection/src/types.ts](frontend/connection/src/types.ts)
- [frontend/connection/src/utils.test.ts](frontend/connection/src/utils.test.ts)
- [frontend/connection/src/utils.ts](frontend/connection/src/utils.ts)
- [frontend/lib/src/AppNode.ts](frontend/lib/src/AppNode.ts)
- [frontend/lib/src/RootStyleProvider.tsx](frontend/lib/src/RootStyleProvider.tsx)
- [frontend/lib/src/components/core/IsDialogContext.ts](frontend/lib/src/components/core/IsDialogContext.ts)
- [frontend/lib/src/components/core/IsSidebarContext.ts](frontend/lib/src/components/core/IsSidebarContext.ts)
- [frontend/lib/src/components/core/Portal/PortalContext.tsx](frontend/lib/src/components/core/Portal/PortalContext.tsx)
- [frontend/lib/src/components/core/Portal/PortalProvider.test.tsx](frontend/lib/src/components/core/Portal/PortalProvider.test.tsx)
- [frontend/lib/src/components/core/Portal/PortalProvider.tsx](frontend/lib/src/components/core/Portal/PortalProvider.tsx)
- [frontend/lib/src/components/core/Portal/RenderInPortalIfExists.tsx](frontend/lib/src/components/core/Portal/RenderInPortalIfExists.tsx)
- [frontend/lib/src/components/core/Portal/constants.ts](frontend/lib/src/components/core/Portal/constants.ts)
- [frontend/lib/src/components/core/SidebarConfigContext.tsx](frontend/lib/src/components/core/SidebarConfigContext.tsx)
- [frontend/lib/src/components/elements/Spinner/Spinner.test.tsx](frontend/lib/src/components/elements/Spinner/Spinner.test.tsx)
- [frontend/lib/src/components/elements/Spinner/Spinner.tsx](frontend/lib/src/components/elements/Spinner/Spinner.tsx)
- [frontend/lib/src/components/elements/Spinner/styled-components.ts](frontend/lib/src/components/elements/Spinner/styled-components.ts)
- [frontend/lib/src/components/elements/Spinner/utils.test.ts](frontend/lib/src/components/elements/Spinner/utils.test.ts)
- [frontend/lib/src/components/elements/Spinner/utils.ts](frontend/lib/src/components/elements/Spinner/utils.ts)
- [frontend/lib/src/components/shared/Icon/DynamicIcon.test.tsx](frontend/lib/src/components/shared/Icon/DynamicIcon.test.tsx)
- [frontend/lib/src/components/shared/Icon/DynamicIcon.tsx](frontend/lib/src/components/shared/Icon/DynamicIcon.tsx)
- [frontend/lib/src/components/shared/Icon/Material/MaterialFontIcon.tsx](frontend/lib/src/components/shared/Icon/Material/MaterialFontIcon.tsx)
- [frontend/lib/src/components/shared/Icon/Material/styled-components.ts](frontend/lib/src/components/shared/Icon/Material/styled-components.ts)
- [frontend/lib/src/components/shared/Icon/styled-components.ts](frontend/lib/src/components/shared/Icon/styled-components.ts)
- [frontend/lib/src/hostComm/HostCommunicationManager.test.tsx](frontend/lib/src/hostComm/HostCommunicationManager.test.tsx)
- [frontend/lib/src/hostComm/HostCommunicationManager.tsx](frontend/lib/src/hostComm/HostCommunicationManager.tsx)
- [frontend/lib/src/hostComm/types.ts](frontend/lib/src/hostComm/types.ts)
- [frontend/lib/src/index.ts](frontend/lib/src/index.ts)
- [frontend/lib/src/render-tree/AppNode.interface.ts](frontend/lib/src/render-tree/AppNode.interface.ts)
- [frontend/lib/src/render-tree/AppRoot.test.ts](frontend/lib/src/render-tree/AppRoot.test.ts)
- [frontend/lib/src/render-tree/AppRoot.ts](frontend/lib/src/render-tree/AppRoot.ts)
- [frontend/lib/src/render-tree/BlockNode.test.ts](frontend/lib/src/render-tree/BlockNode.test.ts)
- [frontend/lib/src/render-tree/BlockNode.ts](frontend/lib/src/render-tree/BlockNode.ts)
- [frontend/lib/src/render-tree/ElementNode.test.ts](frontend/lib/src/render-tree/ElementNode.test.ts)
- [frontend/lib/src/render-tree/ElementNode.ts](frontend/lib/src/render-tree/ElementNode.ts)
- [frontend/lib/src/render-tree/TransientNode.test.ts](frontend/lib/src/render-tree/TransientNode.test.ts)
- [frontend/lib/src/render-tree/TransientNode.ts](frontend/lib/src/render-tree/TransientNode.ts)
- [frontend/lib/src/render-tree/test-utils.ts](frontend/lib/src/render-tree/test-utils.ts)
- [frontend/lib/src/render-tree/visitors/SetNodeByDeltaPathVisitor.test.ts](frontend/lib/src/render-tree/visitors/SetNodeByDeltaPathVisitor.test.ts)
- [frontend/lib/src/render-tree/visitors/SetNodeByDeltaPathVisitor.ts](frontend/lib/src/render-tree/visitors/SetNodeByDeltaPathVisitor.ts)
- [frontend/lib/src/test_util.tsx](frontend/lib/src/test_util.tsx)
- [frontend/lib/src/theme/primitives/sizes.ts](frontend/lib/src/theme/primitives/sizes.ts)
- [frontend/lib/src/theme/primitives/zIndices.ts](frontend/lib/src/theme/primitives/zIndices.ts)
- [frontend/lib/src/util/utils.test.ts](frontend/lib/src/util/utils.test.ts)
- [frontend/lib/src/util/utils.ts](frontend/lib/src/util/utils.ts)
- [frontend/test-globals.d.ts](frontend/test-globals.d.ts)
- [frontend/utils/src/config/index.ts](frontend/utils/src/config/index.ts)
- [proto/streamlit/proto/Spinner.proto](proto/streamlit/proto/Spinner.proto)

</details>



## Purpose and Scope

This document provides a deep dive into the React-based frontend architecture of Streamlit. The frontend is structured as a Yarn workspace monorepo across multiple packages: `@streamlit/app` (the application shell), `@streamlit/lib` (reusable UI components and logic), `@streamlit/connection` (backend communication), and `@streamlit/protobuf` (message definitions).

The core of the frontend is the `App` class component [`frontend/app/src/App.tsx:17-218]()`, which serves as the central orchestrator for state management, communication lifecycle, and rendering delegation.

Key technical areas covered:
- The `App` component's role in managing global state and communication managers.
- `ConnectionManager` and the WebSocket message handling flow.
- The render tree structure via `AppRoot`, `BlockNode`, and `ElementNode`.
- Theme management through `ThemeManager` and the theme hashing system.
- Layout orchestration via `AppView` and sidebar management.

Sources: [`frontend/app/src/App.tsx:17-218](), [`frontend/lib/src/AppNode.ts:1-25]()`

---

## Core Application Initialization & Code Entity Mapping

The Streamlit frontend application bootstrap sequence initializes communication clients, widget state managers, and component registries before mounting the root React tree.

```mermaid
graph TD
    AppShell["Frontend App Shell<br/>frontend/app/src/App.tsx"]
    Constructor["App.constructor()<br/>frontend/app/src/App.tsx:285"]
    WidgetMgr["WidgetStateManager<br/>frontend/lib/src/WidgetStateManager.ts"]
    HostCommMgr["HostCommunicationManager<br/>frontend/lib/src/hostComm/HostCommunicationManager.tsx"]
    Endpoints["DefaultStreamlitEndpoints<br/>frontend/connection/src/DefaultStreamlitEndpoints.ts"]
    UploadClient["FileUploadClient<br/>frontend/lib/src/FileUploadClient.ts"]
    CompRegistry["ComponentRegistry<br/>frontend/lib/src/components/widgets/CustomComponent/ComponentRegistry.ts"]
    
    AppShell --> Constructor
    Constructor --> WidgetMgr
    Constructor --> HostCommMgr
    Constructor --> Endpoints
    Constructor --> UploadClient
    Constructor --> CompRegistry
```

**Sources:** [`frontend/app/src/App.tsx:285-462](), [`frontend/lib/src/WidgetStateManager.ts](), [`frontend/lib/src/hostComm/HostCommunicationManager.tsx]()`

---

## Render Tree Architecture (`AppRoot` & `AppNode`)

Streamlit manages its UI element hierarchy using an immutable-style tree structure rooted at `AppRoot` [`frontend/lib/src/render-tree/AppRoot.ts]()`. 

### Node Hierarchy

The render tree consists of several node types defined in [`frontend/lib/src/AppNode.ts:1-25]()`:
- `AppRoot`: The top-level container holding the main area, sidebar, bottom container, and event container.
- `BlockNode`: Represents layout containers (columns, containers, expanders, tabs) that contain children.
- `ElementNode`: Represents individual leaf UI elements (text, charts, widgets) bound to a specific protobuf element message and metadata.
- `TransientNode`: Handles temporary elements or overlays.

```mermaid
graph TD
    Root["AppRoot<br/>frontend/lib/src/render-tree/AppRoot.ts"]
    Main["main: BlockNode"]
    Sidebar["sidebar: BlockNode"]
    Bottom["bottom: BlockNode"]
    Event["event: BlockNode"]
    
    Element1["ElementNode<br/>frontend/lib/src/render-tree/ElementNode.ts"]
    Element2["ElementNode"]
    
    Root --> Main
    Root --> Sidebar
    Root --> Bottom
    Root --> Event
    Main --> Element1
    Sidebar --> Element2
```

**Sources:** [`frontend/lib/src/AppNode.ts:1-25](), [`frontend/lib/src/render-tree/AppRoot.ts](), [`frontend/lib/src/render-tree/ElementNode.ts]()`

---

## Backend Communication & Message Pipeline

The frontend communicates with the Python backend via `ConnectionManager` [`frontend/connection/src/ConnectionManager.ts]()`. Before establishing a persistent WebSocket stream, it performs initialization pings.

### Message Flow and Dispatching

Incoming WebSocket messages (`ForwardMsg`) are processed through the message dispatch pipeline in `App.tsx`:

```mermaid
graph TD
    WS["WebSocket Stream<br/>/_stcore/stream"] --> ConnMgr["ConnectionManager<br/>frontend/connection/src/ConnectionManager.ts"]
    ConnMgr --> AppHandleMessage["App.handleMessage()<br/>frontend/app/src/App.tsx:928"]
    
    AppHandleMessage --> NewSession["handleNewSession()<br/>frontend/app/src/App.tsx:1075"]
    AppHandleMessage --> Delta["handleDeltaMsg()<br/>frontend/app/src/App.tsx:1278"]
    AppHandleMessage --> PageConfig["handlePageConfigChanged()<br/>frontend/app/src/App.tsx:1007"]
    AppHandleMessage --> ScriptFinished["handleScriptFinished()<br/>frontend/app/src/App.tsx:1377"]
    
    Delta --> AppRootUpdate["Update AppRoot Tree Elements"]
```

| ForwardMsg Type | Handler Method | Action |
|----------------|----------------|--------|
| `newSession` | `handleNewSession` [`frontend/app/src/App.tsx:1075]() | Resets session state, initializes script run ID, applies initial theme. |
| `delta` | `handleDeltaMsg` [`frontend/app/src/App.tsx:1278]() | Modifies the `elements` (`AppRoot`) tree to insert or update UI blocks and elements. |
| `pageConfigChanged` | `handlePageConfigChanged` [`frontend/app/src/App.tsx:1007]() | Updates window title, favicon, and layout mode (wide/centered). |
| `scriptFinished` | `handleScriptFinished` [`frontend/app/src/App.tsx:1377]() | Updates execution state to `NOT_RUNNING` and flushes pending handlers. |

**Sources:** [`frontend/app/src/App.tsx:928-1390](), [`frontend/connection/src/ConnectionManager.ts]()`

---

## Theme Management & Styling System

Theme configuration is managed through `ThemeManager` [`frontend/app/src/util/useThemeManager.ts]()` and Emotion's `ThemeProvider` [`frontend/lib/src/components/core/ThemeProvider.tsx]()`.

### Theme Hashing and Customization

When a `NewSession` message arrives, the frontend hashes the incoming `CustomThemeConfig` to avoid redundant style re-calculations:
1. `App.handleNewSession` evaluates the incoming theme definition [`frontend/app/src/App.tsx:1128-1140]()`.
2. `createCustomThemes` [`frontend/lib/src/index.ts]()` builds the color palettes and typographic scales.
3. The `ThemeManager` updates the active theme context, propagating changes down to all styled components.

### Sidebar Theming

The sidebar supports independent styling and background definitions via `StyledSidebar` [`frontend/app/src/components/Sidebar/styled-components.ts:55-102]()`, which explicitly calculates its `colorScheme` based on whether the background is light or dark.

Sources: [`frontend/app/src/App.tsx:1128-1168](), [`frontend/app/src/util/useThemeManager.ts](), [`frontend/app/src/components/Sidebar/styled-components.ts:55-102]()`

---

## Layout & Widget State Management

The layout orchestration is handled by `AppView` [`frontend/app/src/components/AppView/AppView.tsx:156()`]. It structures the primary content area, sidebar, top bar, and toast notification container.

### Widget Interaction Flow

Interactive widgets (such as buttons, text inputs, and sliders) interact with the backend via `WidgetStateManager` [`frontend/lib/src/WidgetStateManager.ts]()`:
1. User interacts with a widget component.
2. The component invokes `widgetMgr.setWidgetValue` [`frontend/lib/src/WidgetStateManager.ts]()`.
3. The widget manager updates local states, coalesces form data, and triggers a rerun by sending a `BackMsg` containing `WidgetStates` to the backend [`frontend/app/src/App.tsx:356`()].

Sources: [`frontend/app/src/components/AppView/AppView.tsx:156-250](), [`frontend/lib/src/WidgetStateManager.ts]()`

---

# Page: Backend API & DeltaGenerator

# Backend API & DeltaGenerator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/__snapshots__/linux/st_dialog_test/st_dialog-with_inline_error[chromium].png](e2e_playwright/__snapshots__/linux/st_dialog_test/st_dialog-with_inline_error[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_markdown_test/st_markdown-unsafe_allow_html_with_help[webkit].png](e2e_playwright/__snapshots__/linux/st_markdown_test/st_markdown-unsafe_allow_html_with_help[webkit].png)
- [frontend/lib/src/components/elements/Markdown/Markdown.test.tsx](frontend/lib/src/components/elements/Markdown/Markdown.test.tsx)
- [frontend/lib/src/components/elements/Markdown/Markdown.tsx](frontend/lib/src/components/elements/Markdown/Markdown.tsx)
- [lib/streamlit/__init__.py](lib/streamlit/__init__.py)
- [lib/streamlit/cursor.py](lib/streamlit/cursor.py)
- [lib/streamlit/delta_generator.py](lib/streamlit/delta_generator.py)
- [lib/streamlit/elements/alert.py](lib/streamlit/elements/alert.py)
- [lib/streamlit/elements/exception.py](lib/streamlit/elements/exception.py)
- [lib/streamlit/elements/heading.py](lib/streamlit/elements/heading.py)
- [lib/streamlit/elements/json.py](lib/streamlit/elements/json.py)
- [lib/streamlit/elements/lib/column_config_utils.py](lib/streamlit/elements/lib/column_config_utils.py)
- [lib/streamlit/elements/markdown.py](lib/streamlit/elements/markdown.py)
- [lib/streamlit/elements/progress.py](lib/streamlit/elements/progress.py)
- [lib/streamlit/elements/spinner.py](lib/streamlit/elements/spinner.py)
- [lib/streamlit/elements/text.py](lib/streamlit/elements/text.py)
- [lib/streamlit/elements/write.py](lib/streamlit/elements/write.py)
- [lib/streamlit/error_util.py](lib/streamlit/error_util.py)
- [lib/streamlit/logger.py](lib/streamlit/logger.py)
- [lib/streamlit/string_util.py](lib/streamlit/string_util.py)
- [lib/streamlit/type_util.py](lib/streamlit/type_util.py)
- [lib/tests/streamlit/components/v2/test_get_bidi_component_manager.py](lib/tests/streamlit/components/v2/test_get_bidi_component_manager.py)
- [lib/tests/streamlit/cursor_test.py](lib/tests/streamlit/cursor_test.py)
- [lib/tests/streamlit/dataframe/lazy_df_adapters_test.py](lib/tests/streamlit/dataframe/lazy_df_adapters_test.py)
- [lib/tests/streamlit/dataframe/lazy_df_source_test.py](lib/tests/streamlit/dataframe/lazy_df_source_test.py)
- [lib/tests/streamlit/delta_generator_test.py](lib/tests/streamlit/delta_generator_test.py)
- [lib/tests/streamlit/elements/alert_test.py](lib/tests/streamlit/elements/alert_test.py)
- [lib/tests/streamlit/elements/exception_test.py](lib/tests/streamlit/elements/exception_test.py)
- [lib/tests/streamlit/elements/heading_test.py](lib/tests/streamlit/elements/heading_test.py)
- [lib/tests/streamlit/elements/json_test.py](lib/tests/streamlit/elements/json_test.py)
- [lib/tests/streamlit/elements/lib/column_config_utils_test.py](lib/tests/streamlit/elements/lib/column_config_utils_test.py)
- [lib/tests/streamlit/elements/markdown_test.py](lib/tests/streamlit/elements/markdown_test.py)
- [lib/tests/streamlit/elements/progress_test.py](lib/tests/streamlit/elements/progress_test.py)
- [lib/tests/streamlit/error_util_test.py](lib/tests/streamlit/error_util_test.py)
- [lib/tests/streamlit/logger_test.py](lib/tests/streamlit/logger_test.py)
- [lib/tests/streamlit/platform_test.py](lib/tests/streamlit/platform_test.py)
- [lib/tests/streamlit/runtime/parallel_fragment_coordinator_test.py](lib/tests/streamlit/runtime/parallel_fragment_coordinator_test.py)
- [lib/tests/streamlit/runtime/scriptrunner/magic_funcs_test.py](lib/tests/streamlit/runtime/scriptrunner/magic_funcs_test.py)
- [lib/tests/streamlit/runtime/uploaded_file_manager_test.py](lib/tests/streamlit/runtime/uploaded_file_manager_test.py)
- [lib/tests/streamlit/spinner_test.py](lib/tests/streamlit/spinner_test.py)
- [lib/tests/streamlit/streamlit_test.py](lib/tests/streamlit/streamlit_test.py)
- [lib/tests/streamlit/string_util_test.py](lib/tests/streamlit/string_util_test.py)
- [lib/tests/streamlit/type_util_test.py](lib/tests/streamlit/type_util_test.py)
- [lib/tests/streamlit/write_test.py](lib/tests/streamlit/write_test.py)
- [proto/streamlit/proto/Progress.proto](proto/streamlit/proto/Progress.proto)

</details>



This page provides a technical deep dive into the **DeltaGenerator** system, the core engine of the Streamlit backend. It explains how `st.*` commands are translated into UI elements, the cursor-based positioning system, and the singleton architecture that powers the public API.

## API Architecture Overview

The Streamlit API is built around the `DeltaGenerator` class, which handles element creation and message passing to the frontend. The public API exposes methods through global DeltaGenerator instances, while the underlying system uses protobuf messages for communication.

**DeltaGenerator System Architecture**
```mermaid
graph TB
    subgraph "Public API Layer"
        st_write["streamlit.__init__.py: st.write"]
        st_button["streamlit.__init__.py: st.button"]
        st_sidebar["streamlit.__init__.py: sidebar"]
        st_bottom["streamlit.__init__.py: bottom"]
    end
    
    subgraph "DeltaGenerator Singletons"
        _DeltaGeneratorSingleton["delta_generator_singletons.py: DeltaGeneratorSingleton"]
        _main["delta_generator_singletons.py: _main_dg"]
        _sidebar["delta_generator_singletons.py: _sidebar_dg"]
        _event["delta_generator_singletons.py: _event_dg"]
        _bottom["delta_generator_singletons.py: _bottom_dg"]
    end
    
    subgraph "DeltaGenerator Core"
        DeltaGenerator["delta_generator.py: DeltaGenerator"]
        _enqueue["delta_generator.py: _enqueue()"]
        _block["delta_generator.py: _block()"]
        _active_dg["delta_generator.py: property _active_dg"]
    end
    
    subgraph "Element Mixins"
        WriteMixin["write.py: WriteMixin.write()"]
        ButtonMixin["button.py: ButtonMixin.button()"]
        LayoutsMixin["layouts.py: LayoutsMixin.container()"]
        MarkdownMixin["markdown.py: MarkdownMixin.markdown()"]
    end
    
    st_write --> _main
    st_button --> _main
    st_sidebar --> _sidebar
    
    _DeltaGeneratorSingleton --> _main
    _DeltaGeneratorSingleton --> _sidebar
    _DeltaGeneratorSingleton --> _event
    _DeltaGeneratorSingleton --> _bottom
    
    _main --> DeltaGenerator
    _sidebar --> DeltaGenerator
    
    DeltaGenerator --> WriteMixin
    DeltaGenerator --> ButtonMixin
    DeltaGenerator --> LayoutsMixin
    DeltaGenerator --> MarkdownMixin
    
    WriteMixin --> _enqueue
    ButtonMixin --> _enqueue
    LayoutsMixin --> _block
```
Sources: [lib/streamlit/__init__.py:95-116](), [lib/streamlit/delta_generator.py:170-217]()

## The DeltaGenerator Class

The `DeltaGenerator` class is the central object for absorbing changes (Deltas) and sending them to the frontend. It uses a heavy mixin-based architecture to provide the vast array of `st.*` commands.

### Mixin Architecture
Functionality is partitioned into specialized Mixin classes that are inherited by `DeltaGenerator`. This keeps the main class file manageable while providing a unified API.

| Mixin Category | Source File | Examples |
| :--- | :--- | :--- |
| **Basic Elements** | `text.py`, `markdown.py` | `st.text`, `st.markdown` |
| **Widgets** | `button.py`, `slider.py` | `st.button`, `st.slider` |
| **Layouts** | `layouts.py` | `st.columns`, `st.container`, `st.tabs` |
| **Charts** | `vega_charts.py`, `plotly_chart.py` | `st.vega_lite_chart`, `st.plotly_chart` |
| **Data** | `write.py`, `dataframe.py` | `st.write`, `st.dataframe` |

Sources: [lib/streamlit/delta_generator.py:48-109]()

### Core State & Properties
Each `DeltaGenerator` instance tracks its position in the app hierarchy:
*   `_root_container`: The top-level location (Main, Sidebar, Bottom, or Event).
*   `_cursor`: A `Cursor` object that tracks the current placement index for elements.
*   `_parent`: The parent `DeltaGenerator` if this is a nested block.
*   `_block_type`: The type of container if this DG represents a block (e.g., "column", "expander").

Sources: [lib/streamlit/delta_generator.py:255-265]()

## Element Creation Pipeline

When a user calls a command like `st.button("Click")`, the system follows a strict pipeline to synchronize state and notify the frontend.

**Element Creation Sequence**
```mermaid
sequenceDiagram
    participant User as "User Script"
    participant Mixin as "button.py: ButtonMixin"
    participant DG as "delta_generator.py: DeltaGenerator"
    participant Proto as "ForwardMsg_pb2: Protobuf Engine"
    participant SR as "scriptrunner: ScriptRunner"

    User->>Mixin: button(label="Click")
    Mixin->>Mixin: utils.py: compute_and_register_element_id()
    Mixin->>Proto: Create Button protobuf
    Mixin->>DG: _enqueue("button", button_proto)
    DG->>DG: Resolve _active_dg (context stack)
    DG->>DG: Get Delta Path from Cursor
    DG->>SR: scriptrunner.py: enqueue_message(ForwardMsg)
    SR-->>User: Return DeltaGenerator (Locked)
```
Sources: [lib/streamlit/delta_generator.py:440-538](), [lib/streamlit/elements/lib/utils.py:39-40]()

### 1. Element ID Generation
Every element requires a unique ID. For widgets, this is derived from the element type and its parameters (label, key, etc.). If a duplicate ID is detected in the same run, a `StreamlitDuplicateElementId` exception is raised.

### 2. The `_enqueue` Method
The `_enqueue` method is the bottleneck for all UI updates. It:
1.  Identifies the `active_dg` using the `context_dg_stack`.
2.  Constructs a `ForwardMsg`.
3.  Determines the element's position using the `Cursor`.
4.  Sends the message to the `ScriptRunner` via `_enqueue_message`.

Sources: [lib/streamlit/delta_generator.py:440-538](), [lib/streamlit/delta_generator_singletons.py:44-47]()

## Layout & Cursor System

Streamlit uses a cursor-based positioning system to maintain element order across script reruns.

### Cursor Types
*   **Running Cursor**: Used by the main `DeltaGenerator` to place elements sequentially.
*   **Locked Cursor**: Returned after an element is created. It points to a specific index and cannot be used to create new elements (only to overwrite the existing one, e.g., for `st.empty()`).

### Container & Block Logic
Containers (like `st.columns` or `st.container`) are created using the `_block()` method. This creates a `Block` protobuf and returns a new `DeltaGenerator` instance with its own internal cursor.

Sources: [lib/streamlit/delta_generator.py:540-621](), [lib/streamlit/cursor.py:36-37]()

### Context Management (`with` blocks)
`DeltaGenerator` implements `__enter__` and `__exit__` to support the `with` syntax. When entering a block, the DG is pushed onto the `context_dg_stack`.

```python
def __enter__(self) -> None:
    context_dg_stack.set((*context_dg_stack.get(), self))

def __exit__(self, typ, exc, tb) -> Literal[False]:
    context_dg_stack.set(context_dg_stack.get()[:-1])
    return False
```
Sources: [lib/streamlit/delta_generator.py:305-320]()

## Frontend Block Rendering

On the frontend, blocks are rendered by the `Block.tsx` component. It maps the `Block` protobuf to specific React components like `FlexBoxContainer`, `Expander`, or `Tabs`.

**Backend-to-Frontend Entity Mapping**
```mermaid
graph LR
    subgraph "Backend (Python)"
        B_Block["Block_pb2.py: BlockProto"]
        B_Col["Block_pb2.py: Column"]
        B_Exp["Block_pb2.py: Expandable"]
        B_Tabs["Block_pb2.py: TabContainer"]
    end

    subgraph "Frontend (React/TypeScript)"
        F_Block["Block.tsx: Block"]
        F_Flex["FlexBoxContainer.tsx: FlexBoxContainer"]
        F_Col["StyledColumn"]
        F_Exp["Expander.tsx: Expander"]
        F_Tabs["Tabs.tsx: Tabs"]
    end

    B_Block --> F_Block
    B_Col --> F_Col
    B_Exp --> F_Exp
    B_Tabs --> F_Tabs
    F_Block --> F_Flex
```
Sources: [frontend/lib/src/components/core/Block/Block.tsx:157-212](), [lib/streamlit/elements/layouts.py:103-117]()

## Telemetry & Metrics
Streamlit tracks command usage via the `@gather_metrics` decorator. This gathers information about which `st.*` commands are called and their arguments to help improve the library.

Sources: [lib/streamlit/runtime/metrics_util.py:15-35](), [lib/streamlit/runtime/metrics_util.py:191-242]()

---

# Page: Script Execution & Runtime

# Script Execution & Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[chromium].png](e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[chromium].png)
- [e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[firefox].png](e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[firefox].png)
- [e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[webkit].png](e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[webkit].png)
- [e2e_playwright/custom_components/components-e2e-requirements.txt](e2e_playwright/custom_components/components-e2e-requirements.txt)
- [e2e_playwright/lazy_loaded_modules.py](e2e_playwright/lazy_loaded_modules.py)
- [e2e_playwright/lazy_loaded_modules_test.py](e2e_playwright/lazy_loaded_modules_test.py)
- [e2e_playwright/st_dialog.py](e2e_playwright/st_dialog.py)
- [e2e_playwright/st_dialog_test.py](e2e_playwright/st_dialog_test.py)
- [e2e_playwright/st_fragment_key_rerun.py](e2e_playwright/st_fragment_key_rerun.py)
- [e2e_playwright/st_fragment_key_rerun_fast_reruns_disabled.py](e2e_playwright/st_fragment_key_rerun_fast_reruns_disabled.py)
- [e2e_playwright/st_fragment_key_rerun_fast_reruns_disabled_test.py](e2e_playwright/st_fragment_key_rerun_fast_reruns_disabled_test.py)
- [e2e_playwright/st_fragment_key_rerun_test.py](e2e_playwright/st_fragment_key_rerun_test.py)
- [e2e_playwright/st_status.py](e2e_playwright/st_status.py)
- [e2e_playwright/st_status_test.py](e2e_playwright/st_status_test.py)
- [e2e_playwright/theming/custom_theme_test.py](e2e_playwright/theming/custom_theme_test.py)
- [frontend/lib/src/components/elements/Dialog/Dialog.test.tsx](frontend/lib/src/components/elements/Dialog/Dialog.test.tsx)
- [frontend/lib/src/components/elements/Dialog/Dialog.tsx](frontend/lib/src/components/elements/Dialog/Dialog.tsx)
- [frontend/lib/src/theme/utils.test.ts](frontend/lib/src/theme/utils.test.ts)
- [frontend/lib/src/theme/utils.ts](frontend/lib/src/theme/utils.ts)
- [lib/streamlit/config.py](lib/streamlit/config.py)
- [lib/streamlit/elements/__init__.py](lib/streamlit/elements/__init__.py)
- [lib/streamlit/elements/dialog_decorator.py](lib/streamlit/elements/dialog_decorator.py)
- [lib/streamlit/elements/lib/__init__.py](lib/streamlit/elements/lib/__init__.py)
- [lib/streamlit/elements/lib/dialog.py](lib/streamlit/elements/lib/dialog.py)
- [lib/streamlit/elements/lib/mutable_status_container.py](lib/streamlit/elements/lib/mutable_status_container.py)
- [lib/streamlit/runtime/app_session.py](lib/streamlit/runtime/app_session.py)
- [lib/streamlit/runtime/fragment.py](lib/streamlit/runtime/fragment.py)
- [lib/streamlit/runtime/pages_manager.py](lib/streamlit/runtime/pages_manager.py)
- [lib/streamlit/runtime/parallel_coordinator.py](lib/streamlit/runtime/parallel_coordinator.py)
- [lib/streamlit/runtime/scriptrunner/__init__.py](lib/streamlit/runtime/scriptrunner/__init__.py)
- [lib/streamlit/runtime/scriptrunner/script_runner.py](lib/streamlit/runtime/scriptrunner/script_runner.py)
- [lib/streamlit/runtime/scriptrunner_utils/script_requests.py](lib/streamlit/runtime/scriptrunner_utils/script_requests.py)
- [lib/streamlit/runtime/scriptrunner_utils/script_run_context.py](lib/streamlit/runtime/scriptrunner_utils/script_run_context.py)
- [lib/streamlit/runtime/scriptrunner_utils/script_run_context_attr.py](lib/streamlit/runtime/scriptrunner_utils/script_run_context_attr.py)
- [lib/streamlit/runtime/secrets.py](lib/streamlit/runtime/secrets.py)
- [lib/streamlit/runtime/state/__init__.py](lib/streamlit/runtime/state/__init__.py)
- [lib/streamlit/runtime/state/common.py](lib/streamlit/runtime/state/common.py)
- [lib/streamlit/runtime/state/safe_session_state.py](lib/streamlit/runtime/state/safe_session_state.py)
- [lib/streamlit/runtime/state/session_state.py](lib/streamlit/runtime/state/session_state.py)
- [lib/streamlit/runtime/state/widgets.py](lib/streamlit/runtime/state/widgets.py)
- [lib/streamlit/source_util.py](lib/streamlit/source_util.py)
- [lib/streamlit/util.py](lib/streamlit/util.py)
- [lib/streamlit/watcher/__init__.py](lib/streamlit/watcher/__init__.py)
- [lib/streamlit/watcher/event_based_path_watcher.py](lib/streamlit/watcher/event_based_path_watcher.py)
- [lib/streamlit/watcher/local_sources_watcher.py](lib/streamlit/watcher/local_sources_watcher.py)
- [lib/streamlit/watcher/path_watcher.py](lib/streamlit/watcher/path_watcher.py)
- [lib/streamlit/watcher/polling_path_watcher.py](lib/streamlit/watcher/polling_path_watcher.py)
- [lib/streamlit/watcher/util.py](lib/streamlit/watcher/util.py)
- [lib/tests/__init__.py](lib/tests/__init__.py)
- [lib/tests/streamlit/config_test.py](lib/tests/streamlit/config_test.py)
- [lib/tests/streamlit/proto_compatibility_test.py](lib/tests/streamlit/proto_compatibility_test.py)
- [lib/tests/streamlit/runtime/app_session_test.py](lib/tests/streamlit/runtime/app_session_test.py)
- [lib/tests/streamlit/runtime/fragment_test.py](lib/tests/streamlit/runtime/fragment_test.py)
- [lib/tests/streamlit/runtime/pages_manager_test.py](lib/tests/streamlit/runtime/pages_manager_test.py)
- [lib/tests/streamlit/runtime/scriptrunner/script_runner_test.py](lib/tests/streamlit/runtime/scriptrunner/script_runner_test.py)
- [lib/tests/streamlit/runtime/scriptrunner_utils/script_requests_test.py](lib/tests/streamlit/runtime/scriptrunner_utils/script_requests_test.py)
- [lib/tests/streamlit/runtime/scriptrunner_utils/script_run_context_test.py](lib/tests/streamlit/runtime/scriptrunner_utils/script_run_context_test.py)
- [lib/tests/streamlit/runtime/secrets_test.py](lib/tests/streamlit/runtime/secrets_test.py)
- [lib/tests/streamlit/runtime/state/session_state_test.py](lib/tests/streamlit/runtime/state/session_state_test.py)
- [lib/tests/streamlit/runtime/state/widgets_test.py](lib/tests/streamlit/runtime/state/widgets_test.py)
- [lib/tests/streamlit/source_util_test.py](lib/tests/streamlit/source_util_test.py)
- [lib/tests/streamlit/util_test.py](lib/tests/streamlit/util_test.py)
- [lib/tests/streamlit/watcher/event_based_path_watcher_test.py](lib/tests/streamlit/watcher/event_based_path_watcher_test.py)
- [lib/tests/streamlit/watcher/local_sources_watcher_test.py](lib/tests/streamlit/watcher/local_sources_watcher_test.py)
- [lib/tests/streamlit/watcher/path_watcher_test.py](lib/tests/streamlit/watcher/path_watcher_test.py)
- [lib/tests/streamlit/watcher/polling_path_watcher_test.py](lib/tests/streamlit/watcher/polling_path_watcher_test.py)
- [lib/tests/streamlit/watcher/test_data/__init__.py](lib/tests/streamlit/watcher/test_data/__init__.py)
- [lib/tests/streamlit/watcher/test_data/dummy_module1.py](lib/tests/streamlit/watcher/test_data/dummy_module1.py)
- [lib/tests/streamlit/watcher/test_data/dummy_module2.py](lib/tests/streamlit/watcher/test_data/dummy_module2.py)
- [lib/tests/streamlit/watcher/util_test.py](lib/tests/streamlit/watcher/util_test.py)
- [proto/streamlit/proto/NewSession.proto](proto/streamlit/proto/NewSession.proto)

</details>



## Purpose and Scope

This document describes how Streamlit executes user Python scripts and manages the execution lifecycle. It covers the `ScriptRunner` class (`lib/streamlit/runtime/scriptrunner/script_runner.py`) that runs user code in a dedicated thread, the `AppSession` (`lib/streamlit/runtime/app_session.py`) that manages per-user script execution state, the execution control flow via `ScriptRequests` (`lib/streamlit/runtime/scriptrunner_utils/script_requests.py`), fragments (`lib/streamlit/runtime/fragment.py`), and dialog handling (`e2e_playwright/st_dialog.py`).

For information about how the server starts and initializes the Runtime, see [Web Server & Communication](#3.4). For information about session state management, see [Session & State Management](#5). For information about how messages are queued and sent to the frontend, see [Backend API & DeltaGenerator](#3.2).

---

## Architecture Overview

Streamlit's script execution architecture consists of three primary layers:

* **Runtime Layer**: The `Runtime` singleton manages the entire application lifecycle, including all active sessions, media files, caches, and component registries. It runs on the main asyncio event loop.
* **Session Layer**: Each browser tab gets an `AppSession` instance that manages script execution for that specific user session. The `AppSession` owns a `ScriptRunner` and handles rerun requests, file watching, and message queuing.
* **Execution Layer**: The `ScriptRunner` runs in its own thread and executes the user's Python script. It maintains a `ScriptRunContext` that provides access to session state, widget values, and other runtime resources.

### Execution Entity Mapping

The following diagram bridges the natural language concepts of execution to the specific classes and files implementing them in the codebase.

Title: "Execution Entity Mapping"
```mermaid
graph TB
    subgraph "Main Thread (Event Loop)"
        Runtime["Runtime Singleton<br/>lib/streamlit/runtime/runtime.py"]
        SessionMgr["WebsocketSessionManager<br/>lib/streamlit/runtime/websocket_session_manager.py"]
        Runtime -->|manages| SessionMgr
    end
    
    subgraph "Per-User Session (Main Thread)"
        AppSession["AppSession<br/>lib/streamlit/runtime/app_session.py"]
        BrowserQueue["ForwardMsgQueue<br/>lib/streamlit/runtime/forward_msg_queue.py"]
        SessionState["SessionState<br/>lib/streamlit/runtime/state/session_state.py"]
        
        SessionMgr -->|creates/retrieves| AppSession
        AppSession -->|owns| BrowserQueue
        AppSession -->|owns| SessionState
    end
    
    subgraph "Script Thread"
        ScriptRunner["ScriptRunner<br/>lib/streamlit/runtime/scriptrunner/script_runner.py"]
        ScriptRunCtx["ScriptRunContext<br/>lib/streamlit/runtime/scriptrunner_utils/script_run_context.py"]
        UserScript["User Script (streamlit_app.py)"]
        ScriptRequests["ScriptRequests<br/>lib/streamlit/runtime/scriptrunner_utils/script_requests.py"]
        
        AppSession -->|creates| ScriptRunner
        ScriptRunner -->|sets up| ScriptRunCtx
        ScriptRunner -->|executes| UserScript
        ScriptRunner -->|checks| ScriptRequests
        UserScript -->|accesses| ScriptRunCtx
    end
    
    subgraph "Resources"
        ScriptCache["ScriptCache<br/>lib/streamlit/runtime/scriptrunner/script_cache.py"]
        UploadedFileMgr["UploadedFileManager"]
        FragmentStorage["FragmentStorage"]
        
        ScriptRunner -->|uses| ScriptCache
        ScriptRunner -->|uses| UploadedFileMgr
        ScriptRunner -->|uses| FragmentStorage
    end
    
    ScriptRunner -->|emits events to| AppSession
    ScriptRunCtx -->|provides access to| SessionState
    UserScript -->|creates ForwardMsgs| BrowserQueue
```

Sources: [lib/streamlit/runtime/app_session.py:80-181](), [lib/streamlit/runtime/scriptrunner/script_runner.py:169-270](), [lib/streamlit/runtime/scriptrunner_utils/script_run_context.py:35-85]()

---

## ScriptRunner Thread Lifecycle

The `ScriptRunner` executes in a dedicated thread separate from the main event loop. Its lifecycle consists of initialization, script execution loop, and shutdown.

Title: "ScriptRunner Thread Lifecycle"
```mermaid
stateDiagram-v2
    [*] --> Created: AppSession._create_scriptrunner()
    Created --> ThreadStarted: ScriptRunner.start()
    ThreadStarted --> ContextSetup: _run_script_thread()
    
    ContextSetup --> ProcessingRequests: ScriptRunContext created
    
    state ProcessingRequests {
        [*] --> CheckQueue
        CheckQueue --> ExecuteScript: RERUN request
        CheckQueue --> Shutdown: STOP request
        
        ExecuteScript --> SCRIPT_STARTED: emit event
        SCRIPT_STARTED --> CompileScript
        CompileScript --> RunCode: success
        CompileScript --> COMPILE_ERROR: exception
        
        RunCode --> HandleException: StopException/RerunException
        RunCode --> STOPPED_SUCCESS: completed
        RunCode --> COMPILE_ERROR: other exception
        
        HandleException --> STOPPED_FOR_RERUN: RerunException
        HandleException --> STOPPED_SUCCESS: StopException
        
        STOPPED_SUCCESS --> CheckQueue
        STOPPED_FOR_RERUN --> CheckQueue
        COMPILE_ERROR --> CheckQueue
    }
    
    ProcessingRequests --> ShutdownEvent: STOP request
    ShutdownEvent --> [*]: Thread exits
```

Sources: [lib/streamlit/runtime/scriptrunner/script_runner.py:340-475](), [lib/streamlit/runtime/scriptrunner/script_runner.py:75-104]()

### Key Methods

* `ScriptRunner.__init__()` [lib/streamlit/runtime/scriptrunner/script_runner.py:170-260](): Initializes the runner with session ID, main script path, session state, and initial `RerunData`. Creates a `ScriptRequests` queue for handling rerun/stop requests.
* `ScriptRunner.start()` [lib/streamlit/runtime/scriptrunner/script_runner.py:295-308](): Creates and starts the script thread, which runs `_run_script_thread()`.
* `ScriptRunner._run_script_thread()` [lib/streamlit/runtime/scriptrunner/script_runner.py:340-475](): The main entry point for the script thread. Creates a `ScriptRunContext`, attaches it to the thread using `add_script_run_ctx`, and enters the request processing loop.
* `ScriptRunner._run_script()` [lib/streamlit/runtime/scriptrunner/script_runner.py:477-711](): Executes a single script run. Emits `SCRIPT_STARTED`, compiles the script using `ScriptCache`, executes it, and handles any exceptions like `RerunException` or `StopException`.

Sources: [lib/streamlit/runtime/scriptrunner/script_runner.py:170-711]()

---

## Script Execution Events

The `ScriptRunner` emits events via a Blinker signal (`on_event`) that the `AppSession` listens to. These events drive the frontend's script run state display.

| Event | When Emitted | Handler Action |
| :--- | :--- | :--- |
| `SCRIPT_STARTED` [lib/streamlit/runtime/scriptrunner/script_runner.py:84]() | Before executing script | Clear queue (conditionally), send `NewSession` message |
| `SCRIPT_STOPPED_WITH_COMPILE_ERROR` [lib/streamlit/runtime/scriptrunner/script_runner.py:87]() | Compilation fails | Send exception to frontend, mark state as error |
| `SCRIPT_STOPPED_WITH_SUCCESS` [lib/streamlit/runtime/scriptrunner/script_runner.py:91]() | Script completes normally | Send `scriptFinished` message, update state |
| `SCRIPT_STOPPED_FOR_RERUN` [lib/streamlit/runtime/scriptrunner/script_runner.py:94]() | Script interrupted by rerun request | Update state, continue to next iteration |
| `FRAGMENT_STOPPED_WITH_SUCCESS` [lib/streamlit/runtime/scriptrunner/script_runner.py:98]() | Fragment execution completes | Send fragment-specific finished message |
| `ENQUEUE_FORWARD_MSG` [lib/streamlit/runtime/scriptrunner/script_runner.py:109]() | Script creates UI element | Add message to browser queue |
| `SHUTDOWN` [lib/streamlit/runtime/scriptrunner/script_runner.py:103]() | ScriptRunner thread exits | Clean up resources, disconnect session |

Sources: [lib/streamlit/runtime/scriptrunner/script_runner.py:75-104](), [lib/streamlit/runtime/app_session.py:514-667]()

---

## Thread Model & Context

Streamlit uses a multi-threaded architecture where the main thread runs the asyncio event loop and Tornado web server, while each `AppSession` has its own script thread for executing user code.

### Thread Isolation

* **Main Thread**: Runs the `Runtime` singleton, handles WebSocket connections, and flushes message queues.
* **Script Thread**: Executes user Python code. The `ScriptRunContext` is attached to this thread [lib/streamlit/runtime/scriptrunner/script_runner.py:356-371](). Script threads are configured as daemons so the process can exit even if a user script gets stuck in a loop without `st.*` interrupt points [lib/streamlit/runtime/scriptrunner/script_runner.py:126-130]().

### Thread-Local Context

The `ScriptRunContext` is stored in a thread-local variable and provides access to:
* Session ID and Session State (`SafeSessionState`).
* `uploaded_file_mgr` [lib/streamlit/runtime/scriptrunner_utils/script_run_context.py:65]().
* `fragment_storage` and `pages_manager` [lib/streamlit/runtime/scriptrunner_utils/script_run_context.py:69-70]().

Sources: [lib/streamlit/runtime/scriptrunner/script_runner.py:106-121](), [lib/streamlit/runtime/scriptrunner_utils/script_run_context.py:35-85]()

---

## Rerun Mechanisms & Execution Control Flow

Streamlit supports two rerun modes controlled by the `runner.fastReruns` config option:

### Normal Rerun (`fastReruns=False`)
In normal mode, rerun requests are queued in `ScriptRequests` [lib/streamlit/runtime/scriptrunner_utils/script_requests.py:48]() and handled cooperatively by the running `ScriptRunner` by raising a `RerunException` [lib/streamlit/runtime/scriptrunner_utils/exceptions.py:43]().

### Fast Rerun (`fastReruns=True`)
In fast rerun mode, the `AppSession` immediately stops the current `ScriptRunner` via `request_stop()` and creates a new one, providing lower latency at the expense of discarding in-progress work.

Sources: [lib/streamlit/runtime/app_session.py:353-435](), [lib/streamlit/runtime/scriptrunner_utils/script_requests.py:112-143]()

### Execution Control Flow

During script execution, Streamlit periodically checks for execution control requests.

* **`StopException`**: Raised when the script should halt execution [lib/streamlit/runtime/scriptrunner_utils/exceptions.py:44]().
* **`RerunException`**: Raised when the script should restart [lib/streamlit/runtime/scriptrunner_utils/exceptions.py:43]().

The `_maybe_handle_execution_control_request()` method checks the request queue during message enqueuing and session state operations.

Title: "Execution Control Check Logic"
```mermaid
graph TD
    Start["ScriptRunner Thread Execution"]
    Check["_maybe_handle_execution_control_request()"]
    ReqQueue["ScriptRequests Queue"]
    
    Check -->|Polls| ReqQueue
    ReqQueue -->|Has Rerun?| Rerun["Raise RerunException"]
    ReqQueue -->|Has Stop?| Stop["Raise StopException"]
    ReqQueue -->|Empty| Continue["Continue Execution"]
```

Sources: [lib/streamlit/runtime/scriptrunner/script_runner.py:790-817](), [lib/streamlit/runtime/scriptrunner_utils/script_requests.py:112-143]()

---

## Fragment Execution & Dialogs

Fragments (`@st.fragment`) and dialogs (`@st.dialog`) allow parts of a script or modal UIs to execute independently without rerunning the entire application script.

* **Fragment Storage**: Fragments are stored in `FragmentStorage` implementations (e.g. `MemoryFragmentStorage`) [lib/streamlit/runtime/fragment.py:99-170]().
* **Execution**: When `rerun_data.fragment_id` is set, the `ScriptRunner` retrieves the fragment callable and executes it instead of the full script [lib/streamlit/runtime/scriptrunner/script_runner.py:601-651]().
* **Dialogs**: Dialogs render modal components on the frontend and utilize fragment execution semantics under the hood when interacting with widgets inside the modal [e2e_playwright/st_dialog_test.py]().

Sources: [lib/streamlit/runtime/scriptrunner/script_runner.py:601-651](), [lib/streamlit/runtime/fragment.py:99-170]()

---

## MPA v1 Compatibility & Error Handling

### MPA v1 Compatibility
For apps with a legacy `pages/` folder structure, Streamlit wraps the main script in a compatibility layer `_mpa_v1()` that simulates multi-page setup using `st.navigation` [lib/streamlit/runtime/scriptrunner/script_runner.py:127-166]().

### Error Handling
* **Compile Errors**: Caught in `_run_script()` during script parsing and execution setup [lib/streamlit/runtime/scriptrunner/script_runner.py:616-625]().
* **Runtime Errors**: Caught by `exec_func_with_error_handling()` [lib/streamlit/runtime/scriptrunner/exec_code.py:39]().
* **Stack Trace Filtering**: Streamlit filters internal framework frames from stack traces before rendering them via the error handling system.

Sources: [lib/streamlit/runtime/scriptrunner/script_runner.py:127-166](), [lib/streamlit/runtime/scriptrunner/script_runner.py:616-676](), [lib/streamlit/runtime/scriptrunner/exec_code.py:39-41]()

---

# Page: Web Server & Communication

# Web Server & Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/__snapshots__/linux/hostframe_app_test/hostframe_app-theme_message_after[chromium].png](e2e_playwright/__snapshots__/linux/hostframe_app_test/hostframe_app-theme_message_after[chromium].png)
- [e2e_playwright/__snapshots__/linux/hostframe_app_test/hostframe_app-theme_message_after[firefox].png](e2e_playwright/__snapshots__/linux/hostframe_app_test/hostframe_app-theme_message_after[firefox].png)
- [e2e_playwright/__snapshots__/linux/hostframe_app_test/hostframe_app-theme_message_after[webkit].png](e2e_playwright/__snapshots__/linux/hostframe_app_test/hostframe_app-theme_message_after[webkit].png)
- [e2e_playwright/__snapshots__/linux/hostframe_app_test/hostframe_app-theme_message_before[chromium].png](e2e_playwright/__snapshots__/linux/hostframe_app_test/hostframe_app-theme_message_before[chromium].png)
- [e2e_playwright/__snapshots__/linux/hostframe_app_test/hostframe_app-theme_message_before[webkit].png](e2e_playwright/__snapshots__/linux/hostframe_app_test/hostframe_app-theme_message_before[webkit].png)
- [e2e_playwright/__snapshots__/linux/hostframe_app_test/hostframe_app-toolbar_items[chromium].png](e2e_playwright/__snapshots__/linux/hostframe_app_test/hostframe_app-toolbar_items[chromium].png)
- [e2e_playwright/__snapshots__/linux/hostframe_app_test/hostframe_app-toolbar_items[webkit].png](e2e_playwright/__snapshots__/linux/hostframe_app_test/hostframe_app-toolbar_items[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_toast_test/toast-above-dialog[chromium].png](e2e_playwright/__snapshots__/linux/st_toast_test/toast-above-dialog[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_toast_test/toast-above-dialog[firefox].png](e2e_playwright/__snapshots__/linux/st_toast_test/toast-above-dialog[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_toast_test/toast-above-dialog[webkit].png](e2e_playwright/__snapshots__/linux/st_toast_test/toast-above-dialog[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_toast_test/toast-custom-theme[firefox].png](e2e_playwright/__snapshots__/linux/st_toast_test/toast-custom-theme[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_toast_test/toast-default[dark_theme-firefox].png](e2e_playwright/__snapshots__/linux/st_toast_test/toast-default[dark_theme-firefox].png)
- [e2e_playwright/asgi_app.py](e2e_playwright/asgi_app.py)
- [e2e_playwright/asgi_app_test.py](e2e_playwright/asgi_app_test.py)
- [e2e_playwright/hostframe_app.py](e2e_playwright/hostframe_app.py)
- [e2e_playwright/hostframe_app_test.py](e2e_playwright/hostframe_app_test.py)
- [e2e_playwright/mega_tester_app.py](e2e_playwright/mega_tester_app.py)
- [e2e_playwright/mega_tester_app_test.py](e2e_playwright/mega_tester_app_test.py)
- [e2e_playwright/st_app_advanced.py](e2e_playwright/st_app_advanced.py)
- [e2e_playwright/st_app_advanced_script.py](e2e_playwright/st_app_advanced_script.py)
- [e2e_playwright/st_app_advanced_test.py](e2e_playwright/st_app_advanced_test.py)
- [e2e_playwright/st_context.py](e2e_playwright/st_context.py)
- [e2e_playwright/st_context_test.py](e2e_playwright/st_context_test.py)
- [e2e_playwright/st_toast.py](e2e_playwright/st_toast.py)
- [e2e_playwright/st_toast_test.py](e2e_playwright/st_toast_test.py)
- [e2e_playwright/websocket_disconnect.py](e2e_playwright/websocket_disconnect.py)
- [e2e_playwright/websocket_disconnect_test.py](e2e_playwright/websocket_disconnect_test.py)
- [frontend/app/src/components/SkillsNudgeToast/skillsNudge.test.ts](frontend/app/src/components/SkillsNudgeToast/skillsNudge.test.ts)
- [frontend/app/src/components/SkillsNudgeToast/skillsNudge.ts](frontend/app/src/components/SkillsNudgeToast/skillsNudge.ts)
- [frontend/lib/src/BackendOperationClient.test.ts](frontend/lib/src/BackendOperationClient.test.ts)
- [frontend/lib/src/BackendOperationClient.ts](frontend/lib/src/BackendOperationClient.ts)
- [frontend/lib/src/components/core/Block/RenderNodeVisitor.test.tsx](frontend/lib/src/components/core/Block/RenderNodeVisitor.test.tsx)
- [frontend/lib/src/components/core/Block/RenderNodeVisitor.tsx](frontend/lib/src/components/core/Block/RenderNodeVisitor.tsx)
- [frontend/lib/src/components/elements/Toast/Toast.test.tsx](frontend/lib/src/components/elements/Toast/Toast.test.tsx)
- [frontend/lib/src/components/elements/Toast/Toast.tsx](frontend/lib/src/components/elements/Toast/Toast.tsx)
- [frontend/lib/src/components/elements/Toast/toastQueue.ts](frontend/lib/src/components/elements/Toast/toastQueue.ts)
- [frontend/lib/src/render-tree/visitors/ClearStaleNodeVisitor.test.ts](frontend/lib/src/render-tree/visitors/ClearStaleNodeVisitor.test.ts)
- [frontend/lib/src/render-tree/visitors/ClearStaleNodeVisitor.ts](frontend/lib/src/render-tree/visitors/ClearStaleNodeVisitor.ts)
- [frontend/lib/src/render-tree/visitors/ElementsSetVisitor.test.ts](frontend/lib/src/render-tree/visitors/ElementsSetVisitor.test.ts)
- [frontend/lib/src/render-tree/visitors/ElementsSetVisitor.ts](frontend/lib/src/render-tree/visitors/ElementsSetVisitor.ts)
- [frontend/lib/src/render-tree/visitors/FilterMainScriptElementsVisitor.test.ts](frontend/lib/src/render-tree/visitors/FilterMainScriptElementsVisitor.test.ts)
- [frontend/lib/src/render-tree/visitors/FilterMainScriptElementsVisitor.ts](frontend/lib/src/render-tree/visitors/FilterMainScriptElementsVisitor.ts)
- [frontend/lib/src/render-tree/visitors/GetNodeByDeltaPathVisitor.test.ts](frontend/lib/src/render-tree/visitors/GetNodeByDeltaPathVisitor.test.ts)
- [frontend/lib/src/render-tree/visitors/GetNodeByDeltaPathVisitor.ts](frontend/lib/src/render-tree/visitors/GetNodeByDeltaPathVisitor.ts)
- [lib/streamlit/runtime/backend_operation_handler.py](lib/streamlit/runtime/backend_operation_handler.py)
- [lib/streamlit/runtime/context.py](lib/streamlit/runtime/context.py)
- [lib/streamlit/runtime/forward_msg_queue.py](lib/streamlit/runtime/forward_msg_queue.py)
- [lib/streamlit/runtime/runtime.py](lib/streamlit/runtime/runtime.py)
- [lib/streamlit/runtime/session_manager.py](lib/streamlit/runtime/session_manager.py)
- [lib/streamlit/runtime/stats.py](lib/streamlit/runtime/stats.py)
- [lib/streamlit/runtime/websocket_session_manager.py](lib/streamlit/runtime/websocket_session_manager.py)
- [lib/streamlit/starlette.py](lib/streamlit/starlette.py)
- [lib/streamlit/web/server/app_discovery.py](lib/streamlit/web/server/app_discovery.py)
- [lib/streamlit/web/server/component_file_utils.py](lib/streamlit/web/server/component_file_utils.py)
- [lib/streamlit/web/server/server.py](lib/streamlit/web/server/server.py)
- [lib/streamlit/web/server/server_util.py](lib/streamlit/web/server/server_util.py)
- [lib/streamlit/web/server/starlette/starlette_app.py](lib/streamlit/web/server/starlette/starlette_app.py)
- [lib/streamlit/web/server/starlette/starlette_routes.py](lib/streamlit/web/server/starlette/starlette_routes.py)
- [lib/streamlit/web/server/starlette/starlette_server.py](lib/streamlit/web/server/starlette/starlette_server.py)
- [lib/streamlit/web/server/starlette/starlette_static_routes.py](lib/streamlit/web/server/starlette/starlette_static_routes.py)
- [lib/streamlit/web/server/starlette/starlette_websocket.py](lib/streamlit/web/server/starlette/starlette_websocket.py)
- [lib/streamlit/web/skills.py](lib/streamlit/web/skills.py)
- [lib/tests/streamlit/runtime/backend_operation_handler_test.py](lib/tests/streamlit/runtime/backend_operation_handler_test.py)
- [lib/tests/streamlit/runtime/context_test.py](lib/tests/streamlit/runtime/context_test.py)
- [lib/tests/streamlit/runtime/forward_msg_queue_test.py](lib/tests/streamlit/runtime/forward_msg_queue_test.py)
- [lib/tests/streamlit/runtime/runtime_test.py](lib/tests/streamlit/runtime/runtime_test.py)
- [lib/tests/streamlit/runtime/runtime_test_case.py](lib/tests/streamlit/runtime/runtime_test_case.py)
- [lib/tests/streamlit/runtime/runtime_threading_test.py](lib/tests/streamlit/runtime/runtime_threading_test.py)
- [lib/tests/streamlit/runtime/stats_test.py](lib/tests/streamlit/runtime/stats_test.py)
- [lib/tests/streamlit/runtime/websocket_session_manager_test.py](lib/tests/streamlit/runtime/websocket_session_manager_test.py)
- [lib/tests/streamlit/typing/app_types.py](lib/tests/streamlit/typing/app_types.py)
- [lib/tests/streamlit/typing/context_types.py](lib/tests/streamlit/typing/context_types.py)
- [lib/tests/streamlit/typing/user_types.py](lib/tests/streamlit/typing/user_types.py)
- [lib/tests/streamlit/web/server/component_file_utils_test.py](lib/tests/streamlit/web/server/component_file_utils_test.py)
- [lib/tests/streamlit/web/server/server_util_test.py](lib/tests/streamlit/web/server/server_util_test.py)
- [lib/tests/streamlit/web/server/starlette/starlette_app_test.py](lib/tests/streamlit/web/server/starlette/starlette_app_test.py)
- [lib/tests/streamlit/web/server/starlette/starlette_routes_test.py](lib/tests/streamlit/web/server/starlette/starlette_routes_test.py)
- [lib/tests/streamlit/web/server/starlette/starlette_server_test.py](lib/tests/streamlit/web/server/starlette/starlette_server_test.py)
- [lib/tests/streamlit/web/server/starlette/starlette_static_routes_test.py](lib/tests/streamlit/web/server/starlette/starlette_static_routes_test.py)
- [lib/tests/streamlit/web/server/starlette/starlette_websocket_test.py](lib/tests/streamlit/web/server/starlette/starlette_websocket_test.py)
- [lib/tests/streamlit/web/skills_test.py](lib/tests/streamlit/web/skills_test.py)
- [proto/streamlit/proto/ClientState.proto](proto/streamlit/proto/ClientState.proto)
- [specs/2026-05-11-streamlit-skills-cli/product-spec.md](specs/2026-05-11-streamlit-skills-cli/product-spec.md)

</details>



This document covers Streamlit's web server infrastructure and communication protocols. It explains how the Starlette-based server and Uvicorn backend are configured, how real-time communication with browsers is established via WebSockets, how HTTP routes and static assets are served, and how the `Runtime` singleton coordinates session management and message dispatch.

---

## 1. Server Architecture & Starlette Integration

Streamlit's web server is built on top of the Starlette web framework and executed via Uvicorn. The `Server` class in `lib/streamlit/web/server/server.py` orchestrates the initialization of storage managers, the `Runtime` singleton, and the underlying Starlette application server.

**Code-to-System Mapping:**
```mermaid
graph TB
    subgraph "Server Bootstrap"
        ServerClass["Server"]
        UvicornServer["UvicornServer"]
    end
    
    subgraph "Core Components"
        RuntimeSingleton["Runtime"]
        SessionMgr["WebsocketSessionManager"]
        StorageMgr["MemoryMediaFileStorage"]
        UploadMgr["MemoryUploadedFileManager"]
    end
    
    subgraph "Starlette App Layer"
        StarletteApp["Starlette"]
        RouteRegistry["create_streamlit_routes"]
    end

    ServerClass --> UvicornServer
    ServerClass --> RuntimeSingleton
    ServerClass --> StorageMgr
    ServerClass --> UploadMgr
    RuntimeSingleton --> SessionMgr
    UvicornServer --> StarletteApp
    StarletteApp --> RouteRegistry
```
*Sources: [lib/streamlit/web/server/server.py:51-126](), [lib/streamlit/runtime/runtime.py:166-180](), [lib/streamlit/web/server/starlette/starlette_app.py:145-178]()*

---

## 2. Bootstrap and Server Startup

The server lifecycle begins when the CLI invokes the startup sequence. The `Server` instance configures internal storage backends (`MemoryMediaFileStorage` and `MemoryUploadedFileManager`) and creates the `Runtime` instance before starting the Uvicorn-wrapped Starlette server [lib/streamlit/web/server/server.py:51-95]().

**Startup Flow:**
```mermaid
sequenceDiagram
    participant CLI as "streamlit run"
    participant ServerInit as "Server.__init__()"
    participant RuntimeInit as "Runtime.__init__()"
    participant UvicornServer as "UvicornServer.start()"
    participant StarletteApp as "Starlette"

    CLI->>ServerInit: "Server(main_script_path, is_hello)"
    ServerInit->>RuntimeInit: "Runtime(RuntimeConfig)"
    RuntimeInit-->>ServerInit: "Runtime singleton created"
    CLI->>UvicornServer: "await server.start()"
    UvicornServer->>StarletteApp: "create_starlette_app(runtime)"
    StarletteApp-->>UvicornServer: "App ready"
    UvicornServer->>UvicornServer: "Bind socket / Uvicorn run loop"
```
*Sources: [lib/streamlit/web/server/server.py:51-95](), [lib/streamlit/runtime/runtime.py:88-120]()*

---

## 3. HTTP Routes & Endpoints

The Starlette application maps core internal endpoints alongside static asset handlers and custom component routes. The `create_streamlit_routes()` function constructs these routes dynamically based on the current runtime configuration and base URL path [lib/streamlit/web/server/starlette/starlette_app.py:145-178]().

**Reserved Route Prefixes:**
Streamlit enforces reserved route prefixes to prevent user scripts from overriding critical internal endpoints [lib/streamlit/web/server/starlette/starlette_app.py:94-99]():
- `/_stcore/`: Core API endpoints (health checks, uploads, metrics).
- `/media/`: Media file serving.
- `/component/`: Custom component static assets (v1).
- `/static/`: Frontend static assets (JS/CSS bundles).

*Sources: [lib/streamlit/web/server/starlette/starlette_app.py:94-178](), [lib/streamlit/web/server/starlette/starlette_routes.py:1-156]()*

---

## 4. WebSocket Handling & Session Management

Real-time bidirectional communication flows over WebSockets. The `WebsocketSessionManager` handles browser tab connections, mapping them to `AppSession` instances [lib/streamlit/runtime/websocket_session_manager.py:63-136]().

**WebSocket and Session Flow:**
```mermaid
graph TD
    Client["Browser Client"] -->|WebSocket Upgrade| WSHandler["WebSocket Endpoint"]
    WSHandler -->|Connect Request| RuntimeInstance["Runtime"]
    RuntimeInstance -->|connect_session| SessionMgr["WebsocketSessionManager"]
    SessionMgr -->|Get or Create| AppSession["AppSession"]
    AppSession -->|ForwardMsg| WSHandler
    WSHandler -->|Binary Protobuf| Client
```
*Sources: [lib/streamlit/runtime/websocket_session_manager.py:63-136](), [lib/streamlit/runtime/runtime.py:166-180]()*

---

## 5. CORS, XSRF & Security Middleware

Streamlit implements strict security layers around cross-origin requests, XSRF token validation, and path traversal protection.

- **CORS Restrictions:** `allow_all_cross_origin_requests()` permits requests if `server.enableCORS` is disabled or if development mode (`global.developmentMode`) is active [lib/streamlit/web/server/server_util.py:41-50]().
- **XSRF Protection:** `is_xsrf_enabled()` checks configuration options and authentication settings to enforce cookie-based token validation [lib/streamlit/web/server/server_util.py:120-125]().
- **Path Security:** `PathSecurityMiddleware` prevents unauthorized directory traversal attacks when serving static files or custom components [lib/streamlit/web/server/starlette/starlette_app.py:36-38]().

*Sources: [lib/streamlit/web/server/server_util.py:41-125](), [lib/streamlit/web/server/starlette/starlette_app.py:36-38]()*

---

## 6. Runtime Singleton & Async Coordination

The `Runtime` class manages the master execution loop, tracking connection states and dispatching messages. It relies on `AsyncObjects` for event loop coordination [lib/streamlit/runtime/runtime.py:142-164]().

- **Singleton Access:** `Runtime.instance()` retrieves the active runtime instance or raises a `RuntimeError` if uninitialized [lib/streamlit/runtime/runtime.py:169-176]().
- **Runtime States:** The `RuntimeState` enumeration tracks server lifecycles from `INITIAL` through `NO_SESSIONS_CONNECTED`, `ONE_OR_MORE_SESSIONS_CONNECTED`, `STOPPING`, and `STOPPED` [lib/streamlit/runtime/runtime.py:134-140]().

*Sources: [lib/streamlit/runtime/runtime.py:134-180]()*

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[chromium].png](e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[chromium].png)
- [e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[firefox].png](e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[firefox].png)
- [e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[webkit].png](e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[webkit].png)
- [e2e_playwright/theming/custom_theme_test.py](e2e_playwright/theming/custom_theme_test.py)
- [frontend/lib/src/theme/utils.test.ts](frontend/lib/src/theme/utils.test.ts)
- [frontend/lib/src/theme/utils.ts](frontend/lib/src/theme/utils.ts)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-packaged-components.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-packaged-components.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-state-sync.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-state-sync.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-theme-css-variables.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-theme-css-variables.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-troubleshooting.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-troubleshooting.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/cli.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/cli.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/code-organization.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/code-organization.md)
- [lib/streamlit/config.py](lib/streamlit/config.py)
- [lib/streamlit/config_option.py](lib/streamlit/config_option.py)
- [lib/streamlit/config_util.py](lib/streamlit/config_util.py)
- [lib/streamlit/runtime/app_session.py](lib/streamlit/runtime/app_session.py)
- [lib/streamlit/runtime/credentials.py](lib/streamlit/runtime/credentials.py)
- [lib/streamlit/util.py](lib/streamlit/util.py)
- [lib/streamlit/web/bootstrap.py](lib/streamlit/web/bootstrap.py)
- [lib/streamlit/web/cli.py](lib/streamlit/web/cli.py)
- [lib/tests/streamlit/config_option_test.py](lib/tests/streamlit/config_option_test.py)
- [lib/tests/streamlit/config_test.py](lib/tests/streamlit/config_test.py)
- [lib/tests/streamlit/config_util_test.py](lib/tests/streamlit/config_util_test.py)
- [lib/tests/streamlit/proto_compatibility_test.py](lib/tests/streamlit/proto_compatibility_test.py)
- [lib/tests/streamlit/runtime/app_session_test.py](lib/tests/streamlit/runtime/app_session_test.py)
- [lib/tests/streamlit/runtime/credentials_test.py](lib/tests/streamlit/runtime/credentials_test.py)
- [lib/tests/streamlit/util_test.py](lib/tests/streamlit/util_test.py)
- [lib/tests/streamlit/web/bootstrap_test.py](lib/tests/streamlit/web/bootstrap_test.py)
- [lib/tests/streamlit/web/cli_test.py](lib/tests/streamlit/web/cli_test.py)
- [proto/streamlit/proto/NewSession.proto](proto/streamlit/proto/NewSession.proto)

</details>



The Configuration System manages all settings that control Streamlit's behavior, ranging from server and network configuration to visual theme customization. The system provides a hierarchical approach to configuration management supporting multiple input sources, validation, precedence resolution, and runtime modifications.

For detailed technical dives into specific subsystems, see the following child pages:
- [ConfigOption & Configuration Sources](#4.1) — ConfigOption architecture, CLI flags, environment variables, config.toml precedence, config_util helpers, and validation.
- [Theming System](#4.2) — CustomThemeConfig, theme inheritance, createEmotionTheme, theme primitives, sidebar theming, and theming E2E snapshots.

## Configuration Architecture Overview

Configuration settings are represented as `ConfigOption` instances stored within the global `_config_options` dictionary defined in `lib/streamlit/config.py` [lib/streamlit/config.py:38-60](). The system loads defaults from templates, overlays configuration files (`config.toml`), processes environment variables and command-line flags, and exposes options via internal and external APIs.

### Architecture and Code Entities

```mermaid
graph TD
    "ConfigSources"["Configuration Sources"] -->|"Defaults"| "ConfigOptionTemplate"["_config_options_template<br/>lib/streamlit/config.py"]
    "ConfigSources" -->|"TOML Files"| "ParseToml"["_update_config_with_toml()<br/>lib/streamlit/config.py"]
    "ConfigSources" -->|"CLI Flags"| "CliParser"["configurator_options<br/>lib/streamlit/web/cli.py"]
    "ConfigSources" -->|"Runtime API"| "SetUserOption"["set_user_option()<br/>lib/streamlit/config.py"]
    
    "ConfigOptionTemplate" --> "Clone"["Deep Copy"]
    "Clone" --> "ConfigOptions"["_config_options<br/>lib/streamlit/config.py"]
    
    "ParseToml" --> "SetOption"["set_option()<br/>lib/streamlit/config.py"]
    "CliParser" --> "SetOption"
    "SetUserOption" --> "SetOption"
    
    "SetOption" --> "ConfigOptions"
    "ConfigOptions" --> "GetOption"["get_option()<br/>lib/streamlit/config.py"]
    "GetOption" --> "AppSession"["AppSession<br/>lib/streamlit/runtime/app_session.py"]
    "GetOption" --> "NewSessionProto"["NewSession<br/>proto/streamlit/proto/NewSession.proto"]
```

Sources: [lib/streamlit/config.py:38-60](), [lib/streamlit/config.py:128-152]()

## Configuration Sources and Precedence

Streamlit resolves configuration values following a strict precedence order (from lowest to highest priority):

1. **Default Values**: Defined when initializing `ConfigOption` templates [lib/streamlit/config.py:56-56]().
2. **Global TOML**: Loaded from `~/.streamlit/config.toml` [lib/streamlit/config.py:1478-1500]().
3. **Project TOML**: Loaded from `.streamlit/config.toml` relative to the working directory or script path [lib/streamlit/config.py:1478-1500]().
4. **Environment Variables**: Variables matching the `STREAMLIT_SECTION_OPTION` pattern [lib/streamlit/config_option.py:219-228]().
5. **CLI Flags**: Command-line arguments passed to `streamlit run` [lib/streamlit/web/cli.py:44-113]().
6. **Runtime API**: Programmatic overrides set via `st.set_option()` (mapped internally to `set_user_option`) [lib/streamlit/config.py:154-198]().

For a detailed analysis of option parsing, validation, environment variable expansion, and helper functions in `config_util`, see [ConfigOption & Configuration Sources](#4.1).

Sources: [lib/streamlit/config.py:56-56](), [lib/streamlit/config.py:154-198](), [lib/streamlit/config_option.py:219-228](), [lib/streamlit/web/cli.py:44-113]()

## Theme Configuration

The theming subsystem allows granular customization of Streamlit's visual presentation. Theme options are structured around a base configuration and support distinct subsections for light mode, dark mode, and sidebar variants.

Theme properties are synchronized with the frontend via the `NewSession` protocol buffer schema [proto/streamlit/proto/NewSession.proto:48-50](), which carries the `CustomThemeConfig` message to construct emotion-based theme themes in the React frontend [frontend/lib/src/theme/utils.ts:107-128]().

For a complete breakdown of `CustomThemeConfig`, theme inheritance rules, typography/color primitives, and E2E visual snapshots, see [Theming System](#4.2).

Sources: [proto/streamlit/proto/NewSession.proto:48-50](), [frontend/lib/src/theme/utils.ts:107-128]()

---

# Page: ConfigOption & Configuration Sources

# ConfigOption & Configuration Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[chromium].png](e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[chromium].png)
- [e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[firefox].png](e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[firefox].png)
- [e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[webkit].png](e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[webkit].png)
- [e2e_playwright/theming/custom_theme_test.py](e2e_playwright/theming/custom_theme_test.py)
- [frontend/lib/src/theme/utils.test.ts](frontend/lib/src/theme/utils.test.ts)
- [frontend/lib/src/theme/utils.ts](frontend/lib/src/theme/utils.ts)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-packaged-components.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-packaged-components.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-state-sync.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-state-sync.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-theme-css-variables.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-theme-css-variables.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-troubleshooting.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-troubleshooting.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/cli.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/cli.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/code-organization.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/code-organization.md)
- [lib/streamlit/config.py](lib/streamlit/config.py)
- [lib/streamlit/config_option.py](lib/streamlit/config_option.py)
- [lib/streamlit/config_util.py](lib/streamlit/config_util.py)
- [lib/streamlit/runtime/app_session.py](lib/streamlit/runtime/app_session.py)
- [lib/streamlit/runtime/credentials.py](lib/streamlit/runtime/credentials.py)
- [lib/streamlit/util.py](lib/streamlit/util.py)
- [lib/streamlit/web/bootstrap.py](lib/streamlit/web/bootstrap.py)
- [lib/streamlit/web/cli.py](lib/streamlit/web/cli.py)
- [lib/tests/streamlit/config_option_test.py](lib/tests/streamlit/config_option_test.py)
- [lib/tests/streamlit/config_test.py](lib/tests/streamlit/config_test.py)
- [lib/tests/streamlit/config_util_test.py](lib/tests/streamlit/config_util_test.py)
- [lib/tests/streamlit/proto_compatibility_test.py](lib/tests/streamlit/proto_compatibility_test.py)
- [lib/tests/streamlit/runtime/app_session_test.py](lib/tests/streamlit/runtime/app_session_test.py)
- [lib/tests/streamlit/runtime/credentials_test.py](lib/tests/streamlit/runtime/credentials_test.py)
- [lib/tests/streamlit/util_test.py](lib/tests/streamlit/util_test.py)
- [lib/tests/streamlit/web/bootstrap_test.py](lib/tests/streamlit/web/bootstrap_test.py)
- [lib/tests/streamlit/web/cli_test.py](lib/tests/streamlit/web/cli_test.py)
- [proto/streamlit/proto/NewSession.proto](proto/streamlit/proto/NewSession.proto)

</details>



## Purpose and Scope

This page covers Streamlit's configuration system architecture, focusing on the `ConfigOption` class, configuration sources, precedence rules, environment variables, command-line flags, `config.toml` file parsing, and the utility helpers found in `lib/streamlit/config_util.py` and `lib/streamlit/config.py`.

Sources: [lib/streamlit/config.py:15-152](), [lib/streamlit/config_option.py:1-50]()

---

## 1. ConfigOption Architecture & Template

Streamlit configuration options are defined as instances of the `ConfigOption` class. These options are registered in templates and instantiated within global dictionaries in `lib/streamlit/config.py`.

* **`_config_options_template`**: An `OrderedDict` storing all known config options with their default values and metadata before user overrides are applied [lib/streamlit/config.py:56-56]().
* **`_config_options`**: Stores the active, evaluated state of configuration options during runtime [lib/streamlit/config.py:59-59]().
* **`ConfigOption`**: Manages validation, types, sensitivity flags (masking sensitive values like passwords or tokens in logs/CLI), and whether an option can be set dynamically via script API (`scriptable`) [lib/streamlit/config_option.py:20-120]().

```mermaid
graph TD
    Template["_config_options_template [lib/streamlit/config.py:56]"] -->|Instantiates| Option["ConfigOption [lib/streamlit/config_option.py]"]
    Option -->|Stores| State["_config_options [lib/streamlit/config.py:59]"]
    State -->|Evaluated By| Getter["config.get_option()"]

    subgraph "Natural Language & Code Entity Mapping"
        N1["Default Template Store"]:::nl --> C1["_config_options_template"]
        N2["Option Descriptor"]:::nl --> C2["ConfigOption"]
        N3["Active Runtime State"]:::nl --> C3["_config_options"]
    end

    classDef nl fill:none,stroke:none;
```
*Sources: [lib/streamlit/config.py:38-60]*, [lib/streamlit/config_option.py:1-40]*

---

## 2. Configuration Sources & Precedence Hierarchy

Configuration values are gathered from multiple sources, evaluated according to a strict precedence order. When an option is requested via `config.get_option()`, Streamlit resolves values through the following precedence hierarchy (lowest to highest):

1. **Hardcoded Defaults**: Defined in `ConfigOption` initializations within the codebase.
2. **Global `config.toml`**: System-wide or user-level configuration files (e.g., in `~/.streamlit/config.toml`).
3. **Local `config.toml`**: Project-level configuration files located in `.streamlit/config.toml` relative to the running script or working directory.
4. **Environment Variables**: Variables prefixed with `STREAMLIT_` (e.g., `STREAMLIT_SERVER_PORT`).
5. **Command-Line Flags**: Arguments passed directly to the `streamlit run` CLI command (e.g., `--server.port=8501`).
6. **Script API (`st.set_option`)**: Dynamic overrides invoked inside the user's Streamlit application script (restricted to specific `client.*` options) [lib/streamlit/config.py:154-198]().

```mermaid
graph TD
    Defaults["1. Hardcoded Defaults"] --> GlobalTOML["2. Global config.toml"]
    GlobalTOML --> LocalTOML["3. Local .streamlit/config.toml"]
    LocalTOML --> EnvVars["4. Environment Variables (STREAMLIT_*)"]
    EnvVars --> CLIFlags["5. CLI Flags (--section.option)"]
    CLIFlags --> ScriptAPI["6. Script API (st.set_option)"]

    subgraph "Resolution Flow in Code"
        R1["config_util.load_config_from_toml()"]
        R2["os.environ parsing"]
        R3["click CLI parsing in cli.py"]
        R4["config.set_user_option()"]
    end

    classDef nl fill:none,stroke:none;
```
*Sources: [lib/streamlit/config.py:128-198]*, [lib/streamlit/config_util.py:1-80]*

---

## 3. CLI Flags & Environment Variables Mapping

Streamlit automatically maps configuration options to both command-line arguments using Click and environment variables.

### Environment Variable Parsing
Environment variables are inspected for the `STREAMLIT_` prefix. Double underscores (`__`) in environment variable names map to section/option dot-notation separators (e.g., `STREAMLIT_SERVER__PORT` maps to `server.port`).

### CLI Flag Generation
In `lib/streamlit/web/cli.py`, configuration options stored in `_config_options_template` are dynamically converted into Click command-line options via `_convert_config_option_to_click_option()` [lib/streamlit/web/cli.py:42-42](). Sensitive fields (such as auth tokens or private keys where `opt.sensitive` is true) are explicitly flagged to prevent leakage in command outputs or logs [lib/tests/streamlit/cli_test.py:45-47]().

```mermaid
graph TD
    Env["Environment Variable (STREAMLIT_SERVER__PORT)"] -->|Parsed by| ConfigModule["streamlit.config"]
    CLIArg["CLI Flag (--server.port)"] -->|Processed by| ClickCLI["streamlit.web.cli"]
    ClickCLI -->|Updates| ActiveOptions["_config_options"]
    ConfigModule -->|Updates| ActiveOptions

    subgraph "Code Entity Bridge"
        E1["Environment Parsing"]:::nl --> EC1["streamlit.config"]
        E2["CLI Argument Binding"]:::nl --> EC2["streamlit.web.cli:_convert_config_option_to_click_option"]
    end

    classDef nl fill:none,stroke:none;
```
*Sources: [lib/streamlit/config.py:83-92]*, [lib/streamlit/web/cli.py:40-50]*, [lib/tests/streamlit/cli_test.py:45-48]*

---

## 4. `config_util` Helpers & Validation

The `lib/streamlit/config_util.py` module supplies helper functions to parse TOML formatting, validate section headers, and enforce type constraints on configuration values.

* **TOML Parsing**: Reads configuration files safely, catching syntax errors and mapping key-value pairs back to `ConfigOption` definitions.
* **Validation**: Ensures that types provided via environment overrides, CLI inputs, or files match the expected type defined in `ConfigOption` (e.g., enforcing booleans for flags like `server.enableCORS` or integers for `server.port`).
* **Error Handling**: Raises `StreamlitAPIException` or custom parsing errors when unrecognized options or malformed sections are encountered [lib/streamlit/config.py:188-194]().

```mermaid
graph TD
    RawInput["Raw TOML / CLI / Env Input"] --> Util["config_util Helpers"]
    Util --> Validate["Type & Section Validation"]
    Validate -->|Valid| Commit["Commit to _config_options"]
    Validate -->|Invalid| Raise["Raise StreamlitAPIException"]

    subgraph "Code Reference"
        U1["config_util.py"]
        U2["config.py:set_option()"]
        U3["errors.py:StreamlitAPIException"]
    end

    classDef nl fill:none,stroke:none;
```
*Sources: [lib/streamlit/config.py:128-152]*, [lib/streamlit/config_util.py:1-90]*, [lib/streamlit/errors.py:1-40]*

---

# Page: Theming System

# Theming System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[chromium].png](e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[chromium].png)
- [e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[firefox].png](e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[firefox].png)
- [e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[webkit].png](e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[webkit].png)
- [e2e_playwright/__snapshots__/linux/sidebar_custom_theme_test/sidebar_custom_theme[chromium].png](e2e_playwright/__snapshots__/linux/sidebar_custom_theme_test/sidebar_custom_theme[chromium].png)
- [e2e_playwright/__snapshots__/linux/sidebar_custom_theme_test/sidebar_custom_theme[firefox].png](e2e_playwright/__snapshots__/linux/sidebar_custom_theme_test/sidebar_custom_theme[firefox].png)
- [e2e_playwright/__snapshots__/linux/sidebar_custom_theme_test/sidebar_custom_theme[webkit].png](e2e_playwright/__snapshots__/linux/sidebar_custom_theme_test/sidebar_custom_theme[webkit].png)
- [e2e_playwright/__snapshots__/linux/snowflake_dark_theme_test/snowflake_dark_theme[chromium].png](e2e_playwright/__snapshots__/linux/snowflake_dark_theme_test/snowflake_dark_theme[chromium].png)
- [e2e_playwright/__snapshots__/linux/snowflake_dark_theme_test/snowflake_dark_theme[firefox].png](e2e_playwright/__snapshots__/linux/snowflake_dark_theme_test/snowflake_dark_theme[firefox].png)
- [e2e_playwright/__snapshots__/linux/snowflake_dark_theme_test/snowflake_dark_theme[webkit].png](e2e_playwright/__snapshots__/linux/snowflake_dark_theme_test/snowflake_dark_theme[webkit].png)
- [e2e_playwright/__snapshots__/linux/snowflake_light_theme_test/snowflake_light_theme[chromium].png](e2e_playwright/__snapshots__/linux/snowflake_light_theme_test/snowflake_light_theme[chromium].png)
- [e2e_playwright/__snapshots__/linux/snowflake_light_theme_test/snowflake_light_theme[firefox].png](e2e_playwright/__snapshots__/linux/snowflake_light_theme_test/snowflake_light_theme[firefox].png)
- [e2e_playwright/__snapshots__/linux/snowflake_light_theme_test/snowflake_light_theme[webkit].png](e2e_playwright/__snapshots__/linux/snowflake_light_theme_test/snowflake_light_theme[webkit].png)
- [e2e_playwright/__snapshots__/linux/theme_font_weights_test/custom_weights_app[chromium].png](e2e_playwright/__snapshots__/linux/theme_font_weights_test/custom_weights_app[chromium].png)
- [e2e_playwright/__snapshots__/linux/theme_font_weights_test/custom_weights_app[firefox].png](e2e_playwright/__snapshots__/linux/theme_font_weights_test/custom_weights_app[firefox].png)
- [e2e_playwright/__snapshots__/linux/theme_font_weights_test/custom_weights_app[webkit].png](e2e_playwright/__snapshots__/linux/theme_font_weights_test/custom_weights_app[webkit].png)
- [e2e_playwright/__snapshots__/linux/theme_from_window_test/theme_from_window_variable[chromium].png](e2e_playwright/__snapshots__/linux/theme_from_window_test/theme_from_window_variable[chromium].png)
- [e2e_playwright/__snapshots__/linux/theme_from_window_test/theme_from_window_variable[firefox].png](e2e_playwright/__snapshots__/linux/theme_from_window_test/theme_from_window_variable[firefox].png)
- [e2e_playwright/__snapshots__/linux/theme_from_window_test/theme_from_window_variable[webkit].png](e2e_playwright/__snapshots__/linux/theme_from_window_test/theme_from_window_variable[webkit].png)
- [e2e_playwright/theming/custom_theme_test.py](e2e_playwright/theming/custom_theme_test.py)
- [e2e_playwright/theming/sidebar_custom_theme_test.py](e2e_playwright/theming/sidebar_custom_theme_test.py)
- [e2e_playwright/theming/snowflake_dark_theme_test.py](e2e_playwright/theming/snowflake_dark_theme_test.py)
- [e2e_playwright/theming/snowflake_light_theme_test.py](e2e_playwright/theming/snowflake_light_theme_test.py)
- [e2e_playwright/theming/theme_font_weights_test.py](e2e_playwright/theming/theme_font_weights_test.py)
- [frontend/app/src/ThemedApp.test.tsx](frontend/app/src/ThemedApp.test.tsx)
- [frontend/app/src/ThemedApp.tsx](frontend/app/src/ThemedApp.tsx)
- [frontend/app/src/components/Sidebar/ThemedSidebar.test.tsx](frontend/app/src/components/Sidebar/ThemedSidebar.test.tsx)
- [frontend/app/src/components/Sidebar/ThemedSidebar.tsx](frontend/app/src/components/Sidebar/ThemedSidebar.tsx)
- [frontend/app/src/styled-components.ts](frontend/app/src/styled-components.ts)
- [frontend/app/src/util/useThemeManager.test.ts](frontend/app/src/util/useThemeManager.test.ts)
- [frontend/app/src/util/useThemeManager.ts](frontend/app/src/util/useThemeManager.ts)
- [frontend/lib/src/RootStyleProvider.tsx](frontend/lib/src/RootStyleProvider.tsx)
- [frontend/lib/src/components/core/IsDialogContext.ts](frontend/lib/src/components/core/IsDialogContext.ts)
- [frontend/lib/src/components/core/IsSidebarContext.ts](frontend/lib/src/components/core/IsSidebarContext.ts)
- [frontend/lib/src/components/core/Portal/PortalContext.tsx](frontend/lib/src/components/core/Portal/PortalContext.tsx)
- [frontend/lib/src/components/core/Portal/PortalProvider.test.tsx](frontend/lib/src/components/core/Portal/PortalProvider.test.tsx)
- [frontend/lib/src/components/core/Portal/PortalProvider.tsx](frontend/lib/src/components/core/Portal/PortalProvider.tsx)
- [frontend/lib/src/components/core/Portal/RenderInPortalIfExists.tsx](frontend/lib/src/components/core/Portal/RenderInPortalIfExists.tsx)
- [frontend/lib/src/components/core/Portal/constants.ts](frontend/lib/src/components/core/Portal/constants.ts)
- [frontend/lib/src/theme/primitives/typography.ts](frontend/lib/src/theme/primitives/typography.ts)
- [frontend/lib/src/theme/primitives/zIndices.ts](frontend/lib/src/theme/primitives/zIndices.ts)
- [frontend/lib/src/theme/utils.test.ts](frontend/lib/src/theme/utils.test.ts)
- [frontend/lib/src/theme/utils.ts](frontend/lib/src/theme/utils.ts)
- [lib/streamlit/config.py](lib/streamlit/config.py)
- [lib/streamlit/runtime/app_session.py](lib/streamlit/runtime/app_session.py)
- [lib/streamlit/util.py](lib/streamlit/util.py)
- [lib/tests/streamlit/config_test.py](lib/tests/streamlit/config_test.py)
- [lib/tests/streamlit/proto_compatibility_test.py](lib/tests/streamlit/proto_compatibility_test.py)
- [lib/tests/streamlit/runtime/app_session_test.py](lib/tests/streamlit/runtime/app_session_test.py)
- [lib/tests/streamlit/util_test.py](lib/tests/streamlit/util_test.py)
- [proto/streamlit/proto/NewSession.proto](proto/streamlit/proto/NewSession.proto)

</details>



Theming in Streamlit enables developers and end-users to customize the visual appearance of their applications, including colors, typography, spacing, border radii, and component-specific variations (such as sidebars and charts). This document details the technical architecture of Streamlit's theming system, covering configuration parsing, protobuf serialization (`CustomThemeConfig`), theme inheritance across sections, Emotion-based theme compilation (`createEmotionTheme`), primitive definitions, sidebar isolation, and automated end-to-end visual regression testing.

---

## 1. Architecture & Protocol Layer

The theming lifecycle spans both the Python backend and the TypeScript/React frontend. Configuration values are defined in `.streamlit/config.toml` under the `[theme]` section (or subsections like `[theme.light]`, `[theme.dark]`, `[theme.sidebar]`), loaded by Python's configuration subsystem [lib/streamlit/config.py:118-126](), and transmitted to the browser client upon session initialization via the `NewSession` protocol buffer message [proto/streamlit/proto/NewSession.proto:48-50]().

### Theme Data Flow Architecture

```mermaid
graph TD
    subcode ["Natural Language & Config Space"]
    A["config.toml Theme Settings"] -->|Parsed by| B["streamlit/config.py"]
    
    subcode2 ["Code Entity Space"]
    B -->|Constructs| C["CustomThemeConfig (NewSession.proto)"]
    C -->|Transmitted via WebSocket| D["AppSession (app_session.py)"]
    D -->|Received by| E["useThemeManager.ts"]
    E -->|Processed by| F["createTheme() in utils.ts"]
    F -->|Compiled into| G["EmotionTheme (RootStyleProvider.tsx)"]
    G -->|Injected into DOM| H["Styled Components & UI Elements"]
```
*Sources: [lib/streamlit/config.py:118-126](), [proto/streamlit/proto/NewSession.proto:48-50](), [lib/streamlit/runtime/app_session.py:34-40](), [frontend/lib/src/theme/utils.ts:107-122]() *

---

## 2. Theme Inheritance & Section Configuration

Streamlit supports multi-category custom themes using `CustomThemeCategories`, allowing distinct styling rules for light, dark, and sidebar viewports [lib/streamlit/config.py:118-126](). 

### Theme Categories

| Category Enum | Config Section | Description |
| :--- | :--- | :--- |
| `CustomThemeCategories.LIGHT` | `[theme.light]` | Overrides applied globally when the app runs in light mode. |
| `CustomThemeCategories.DARK` | `[theme.dark]` | Overrides applied globally when the app runs in dark mode. |
| `CustomThemeCategories.SIDEBAR` | `[theme.sidebar]` | Overrides applied specifically to the sidebar element. |
| `CustomThemeCategories.LIGHT_SIDEBAR` | `[theme.light.sidebar]` | Sidebar overrides specific to light mode. |
| `CustomThemeCategories.DARK_SIDEBAR` | `[theme.dark.sidebar]` | Sidebar overrides specific to dark mode. |

Theme inheritance is handled hierarchically. When a user defines a base theme (e.g., `base = "light"` or `base = "dark"` in `CustomThemeConfig`), Streamlit merges specific option overrides on top of the preset template [proto/streamlit/proto/NewSession.proto:113-113](), [frontend/lib/src/theme/utils.ts:107-122](). Unspecified keys inherit fallback values from `baseTheme`, `lightTheme`, or `darkTheme` [frontend/lib/src/theme/utils.ts:42-42]().

```mermaid
graph TD
    subcode ["Code Entity Space: Inheritance Resolution"]
    I["CustomThemeConfig Proto"] -->|Parsed with base property| J["handleSectionInheritance()"]
    J -->|Merges lightTheme/darkTheme| K["getMergedLightTheme() / getMergedDarkTheme()"]
    K -->|Applies subsection overrides| L["Resolved ThemeConfig"]
```
*Sources: [proto/streamlit/proto/NewSession.proto:113-113](), [frontend/lib/src/theme/utils.ts:42-42](), [frontend/lib/src/theme/utils.ts:107-128]() *

Sources: [lib/streamlit/config.py:118-126](), [lib/tests/streamlit/config_test.py:70-153](), [proto/streamlit/proto/NewSession.proto:48-50](), [frontend/lib/src/theme/utils.ts:107-128]()

---

## 3. Emotion Theme Generation & Theme Primitives

Once the frontend receives the raw `CustomThemeConfig` proto object, `createTheme` and `createEmotionTheme` convert these settings into a fully typed `EmotionTheme` object used by Emotion CSS-in-JS [frontend/lib/src/theme/utils.ts:39-42]().

### Theme Primitives & Modules

- **Typography (`typography.ts`)**: Defines font families (`sansSerif`, `serif`, `monospace`), font weights, sizes, and font face loading rules [frontend/lib/src/theme/primitives/typography.ts:1-1]()
- **Colors (`getColors.ts`)**: Computes derived color tokens (e.g., text contrast, hover states, categorical/sequential/diverging chart color arrays) via `computeDerivedColors` and `createEmotionColors` [frontend/lib/src/theme/utils.ts:39-39]()
- **Shadows (`getShadows.ts`)**: Generates box-shadow primitives and focus rings based on the primary accent color [frontend/lib/src/theme/utils.ts:40-40](), [lib/tests/streamlit/config_test.py:94-145]()
- **Z-Indices (`zIndices.ts`)**: Manages layering hierarchies for modals, tooltips, sidebars, and sticky headers [frontend/lib/src/theme/primitives/zIndices.ts:1-1]()

Sources: [frontend/lib/src/theme/utils.ts:39-52](), [lib/tests/streamlit/config_test.py:94-145]()

---

## 4. Sidebar Theming

Sidebar isolation is managed via React context providers (`IsSidebarContext`) and dedicated sidebar wrapper components (`ThemedSidebar.tsx`) [frontend/app/src/components/Sidebar/ThemedSidebar.tsx:1-1](), [frontend/lib/src/components/core/IsSidebarContext.ts:1-1]().

When rendering within the sidebar boundary, components consume a modified subset of the theme where background colors, border colors, and text colors are overridden by the `sidebar` configuration section (`secondaryBackgroundColor`, `showSidebarBorder`, etc.).

```mermaid
graph TD
    subcode ["Code Entity Space: Sidebar Rendering"]
    M["RootStyleProvider"] -->|Provides Base Theme| N["AppRoot"]
    N -->|Wraps with IsSidebarContext| O["ThemedSidebar.tsx"]
    O -->|Injects Sidebar Theme Overrides| P["Sidebar UI Components & Widgets"]
```
*Sources: [frontend/app/src/components/Sidebar/ThemedSidebar.tsx:1-1](), [frontend/lib/src/components/core/IsSidebarContext.ts:1-1](), [frontend/lib/src/RootStyleProvider.tsx:1-1]() *

Sources: [frontend/app/src/components/Sidebar/ThemedSidebar.tsx:1-1](), [frontend/lib/src/components/core/IsSidebarContext.ts:1-1](), [frontend/lib/src/RootStyleProvider.tsx:1-1]()

---

## 5. End-to-End Testing & Visual Regression Snapshots

Streamlit verifies theme stability and correctness across rendering engines using Playwright E2E tests [e2e_playwright/theming/custom_theme_test.py:1-1]() and automated visual regression snapshot comparisons.

### Key E2E Test Modules

- `e2e_playwright/theming/custom_theme_test.py`: Validates custom primary colors, background rendering, and text contrast.
- `e2e_playwright/theming/sidebar_custom_theme_test.py`: Ensures sidebar-specific theme configurations render correctly across Chromium, Firefox, and WebKit [e2e_playwright/__snapshots__/linux/sidebar_custom_theme_test/sidebar_custom_theme[chromium].png:1-31]().
- `e2e_playwright/theming/snowflake_light_theme_test.py` & `snowflake_dark_theme_test.py`: Validates preset corporate theme configurations.
- `e2e_playwright/theming/theme_font_weights_test.py`: Tests font-weight overrides and custom font face rendering.

Visual snapshots are stored under `e2e_playwright/__snapshots__/` [e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[chromium].png:1-31](). During CI runs, screenshot diffs prevent unintended regressions in CSS-in-JS injection or theme merging logic.

Sources: [e2e_playwright/theming/custom_theme_test.py:1-1](), [e2e_playwright/theming/sidebar_custom_theme_test.py:1-1](), [e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[chromium].png:1-31]()

---

# Page: Session & State Management

# Session & State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[chromium].png](e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[chromium].png)
- [e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[firefox].png](e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[firefox].png)
- [e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[webkit].png](e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[webkit].png)
- [e2e_playwright/st_dialog.py](e2e_playwright/st_dialog.py)
- [e2e_playwright/st_dialog_test.py](e2e_playwright/st_dialog_test.py)
- [e2e_playwright/st_fragment_key_rerun.py](e2e_playwright/st_fragment_key_rerun.py)
- [e2e_playwright/st_fragment_key_rerun_fast_reruns_disabled.py](e2e_playwright/st_fragment_key_rerun_fast_reruns_disabled.py)
- [e2e_playwright/st_fragment_key_rerun_fast_reruns_disabled_test.py](e2e_playwright/st_fragment_key_rerun_fast_reruns_disabled_test.py)
- [e2e_playwright/st_fragment_key_rerun_test.py](e2e_playwright/st_fragment_key_rerun_test.py)
- [e2e_playwright/st_status.py](e2e_playwright/st_status.py)
- [e2e_playwright/st_status_test.py](e2e_playwright/st_status_test.py)
- [e2e_playwright/theming/custom_theme_test.py](e2e_playwright/theming/custom_theme_test.py)
- [frontend/lib/src/components/elements/Dialog/Dialog.test.tsx](frontend/lib/src/components/elements/Dialog/Dialog.test.tsx)
- [frontend/lib/src/components/elements/Dialog/Dialog.tsx](frontend/lib/src/components/elements/Dialog/Dialog.tsx)
- [frontend/lib/src/theme/utils.test.ts](frontend/lib/src/theme/utils.test.ts)
- [frontend/lib/src/theme/utils.ts](frontend/lib/src/theme/utils.ts)
- [lib/streamlit/config.py](lib/streamlit/config.py)
- [lib/streamlit/elements/dialog_decorator.py](lib/streamlit/elements/dialog_decorator.py)
- [lib/streamlit/elements/lib/dialog.py](lib/streamlit/elements/lib/dialog.py)
- [lib/streamlit/elements/lib/mutable_status_container.py](lib/streamlit/elements/lib/mutable_status_container.py)
- [lib/streamlit/runtime/app_session.py](lib/streamlit/runtime/app_session.py)
- [lib/streamlit/runtime/fragment.py](lib/streamlit/runtime/fragment.py)
- [lib/streamlit/runtime/pages_manager.py](lib/streamlit/runtime/pages_manager.py)
- [lib/streamlit/runtime/parallel_coordinator.py](lib/streamlit/runtime/parallel_coordinator.py)
- [lib/streamlit/runtime/scriptrunner/__init__.py](lib/streamlit/runtime/scriptrunner/__init__.py)
- [lib/streamlit/runtime/scriptrunner/script_runner.py](lib/streamlit/runtime/scriptrunner/script_runner.py)
- [lib/streamlit/runtime/scriptrunner_utils/script_requests.py](lib/streamlit/runtime/scriptrunner_utils/script_requests.py)
- [lib/streamlit/runtime/scriptrunner_utils/script_run_context.py](lib/streamlit/runtime/scriptrunner_utils/script_run_context.py)
- [lib/streamlit/runtime/scriptrunner_utils/script_run_context_attr.py](lib/streamlit/runtime/scriptrunner_utils/script_run_context_attr.py)
- [lib/streamlit/runtime/state/__init__.py](lib/streamlit/runtime/state/__init__.py)
- [lib/streamlit/runtime/state/common.py](lib/streamlit/runtime/state/common.py)
- [lib/streamlit/runtime/state/safe_session_state.py](lib/streamlit/runtime/state/safe_session_state.py)
- [lib/streamlit/runtime/state/session_state.py](lib/streamlit/runtime/state/session_state.py)
- [lib/streamlit/runtime/state/widgets.py](lib/streamlit/runtime/state/widgets.py)
- [lib/streamlit/source_util.py](lib/streamlit/source_util.py)
- [lib/streamlit/util.py](lib/streamlit/util.py)
- [lib/tests/streamlit/config_test.py](lib/tests/streamlit/config_test.py)
- [lib/tests/streamlit/proto_compatibility_test.py](lib/tests/streamlit/proto_compatibility_test.py)
- [lib/tests/streamlit/runtime/app_session_test.py](lib/tests/streamlit/runtime/app_session_test.py)
- [lib/tests/streamlit/runtime/fragment_test.py](lib/tests/streamlit/runtime/fragment_test.py)
- [lib/tests/streamlit/runtime/pages_manager_test.py](lib/tests/streamlit/runtime/pages_manager_test.py)
- [lib/tests/streamlit/runtime/scriptrunner/script_runner_test.py](lib/tests/streamlit/runtime/scriptrunner/script_runner_test.py)
- [lib/tests/streamlit/runtime/scriptrunner_utils/script_requests_test.py](lib/tests/streamlit/runtime/scriptrunner_utils/script_requests_test.py)
- [lib/tests/streamlit/runtime/scriptrunner_utils/script_run_context_test.py](lib/tests/streamlit/runtime/scriptrunner_utils/script_run_context_test.py)
- [lib/tests/streamlit/runtime/state/session_state_test.py](lib/tests/streamlit/runtime/state/session_state_test.py)
- [lib/tests/streamlit/runtime/state/widgets_test.py](lib/tests/streamlit/runtime/state/widgets_test.py)
- [lib/tests/streamlit/source_util_test.py](lib/tests/streamlit/source_util_test.py)
- [lib/tests/streamlit/util_test.py](lib/tests/streamlit/util_test.py)
- [proto/streamlit/proto/NewSession.proto](proto/streamlit/proto/NewSession.proto)

</details>



This page provides a high-level overview of session lifecycle management and state systems in Streamlit. A **session** represents a single browser tab's active connection to the Streamlit app, while **state** encompasses user-defined variables (`st.session_state`), internal widget values, URL query parameter bindings, and application context.

This is a PARENT page. Detailed technical explanations of APIs, persistence, and low-level synchronization are documented in the child pages:
- [Session State API & Query Params](#5.1) — covers `st.session_state`, `SafeSessionState`, state persistence, the query parameters proxy, and `st.context`.
- [Widget State Synchronization](#5.2) — covers frontend `WidgetStateManager`, backend `WStates`/`WidgetMetadata`, message coalescing, forms context, and hooks.

---

## Session Architecture Overview

The backend runtime orchestrates sessions via the `Runtime` singleton, which manages an `AppSession` instance for each active browser connection [lib/streamlit/runtime/app_session.py:158-168](). Each `AppSession` owns a `SessionState` container, a `ScriptRunner` thread context, and underlying state mappings.

Title: Session & State Architecture Overview
```mermaid
graph TB
    subgraph "Backend Runtime Space"
        Runtime["Runtime"]
        SessionManager["WebsocketSessionManager"]
        AppSession["AppSession"]
        SessionState["SessionState"]
        WStates["WStates"]
        ScriptRunner["ScriptRunner"]
    end
    
    subgraph "Context System"
        ScriptRunContext["ScriptRunContext"]
        QueryParams["QueryParams"]
    end
    
    subgraph "Frontend Client Space"
        WSConnection["WebSocket Connection"]
        WidgetStateManager["WidgetStateManager"]
    end
    
    Runtime -->|"manages"| SessionManager
    SessionManager -->|"creates/destroys"| AppSession
    AppSession -->|"owns"| SessionState
    SessionState -->|"manages"| WStates
    AppSession -->|"owns"| ScriptRunner
    ScriptRunner -->|"sets up"| ScriptRunContext
    ScriptRunContext -->|"provides access to"| SessionState
    ScriptRunContext -->|"provides access to"| QueryParams
    
    WSConnection -->|"BackMsg (WidgetStates)"| AppSession
    AppSession -->|"ForwardMsg"| WSConnection
    WidgetStateManager -->|"sends updates"| WSConnection
```

Sources:
- [lib/streamlit/runtime/app_session.py:158-168]()
- [lib/streamlit/runtime/state/session_state.py:130-165]()
- [lib/streamlit/runtime/state/query_params.py:24-26]()

---

## 5.1 Session State API & Query Params

User-facing state is exposed via `st.session_state`, which is backed by `SafeSessionState` to ensure thread safety across script execution threads and fragments. Session state coordinates arbitrary key-value storage alongside widget values and handles lifecycle events such as widget staleness checks and pickling-based serializability verification.

Additionally, URL query parameters are exposed through a synchronized proxy (`QueryParams`), allowing bidirectional binding between browser URL parameters and widget states or script variables.

For complete implementation details, see [Session State API & Query Params](#5.1).

Sources:
- [lib/streamlit/runtime/state/session_state.py:534-637]()
- [lib/streamlit/runtime/state/safe_session_state.py:1-50]()

---

## 5.2 Widget State Synchronization

Widget state synchronization bridges user interactions on the frontend with script execution on the backend. The frontend `WidgetStateManager` captures user inputs and bundles them into `WidgetStates` protocol buffer messages sent over the WebSocket connection. On the backend, `WStates` stores these values using "lazy deserialization," keeping values in serialized protobuf format until requested by the script via `WidgetMetadata` definitions.

Title: Widget State Data Flow
```mermaid
sequenceDiagram
    participant FE as WidgetStateManager
    participant AS as AppSession
    participant SS as SessionState
    participant WS as WStates
    participant SR as ScriptRunner

    FE->>AS: BackMsg (WidgetStates Proto)
    AS->>SS: set_widgets_from_proto(proto)
    SS->>WS: set_widget_from_proto(widget_state)
    Note over WS: Value stored as Serialized(proto)
    
    AS->>SR: Trigger Rerun
    SR->>SS: __getitem__(key)
    SS->>WS: __getitem__(widget_id)
    WS->>WS: Deserializes using WidgetMetadata
    WS-->>SR: Returns Python Object
```

For complete implementation details, see [Widget State Synchronization](#5.2).

Sources:
- [lib/streamlit/runtime/state/session_state.py:142-194]()
- [lib/streamlit/runtime/state/widgets.py:39-130]()
- [frontend/lib/src/WidgetStateManager.ts:146-207]()

---

# Page: Session State API & Query Params

# Session State API & Query Params

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/__snapshots__/linux/hostframe_app_test/hostframe_app-theme_message_after[chromium].png](e2e_playwright/__snapshots__/linux/hostframe_app_test/hostframe_app-theme_message_after[chromium].png)
- [e2e_playwright/__snapshots__/linux/hostframe_app_test/hostframe_app-theme_message_after[firefox].png](e2e_playwright/__snapshots__/linux/hostframe_app_test/hostframe_app-theme_message_after[firefox].png)
- [e2e_playwright/__snapshots__/linux/hostframe_app_test/hostframe_app-theme_message_after[webkit].png](e2e_playwright/__snapshots__/linux/hostframe_app_test/hostframe_app-theme_message_after[webkit].png)
- [e2e_playwright/__snapshots__/linux/hostframe_app_test/hostframe_app-theme_message_before[chromium].png](e2e_playwright/__snapshots__/linux/hostframe_app_test/hostframe_app-theme_message_before[chromium].png)
- [e2e_playwright/__snapshots__/linux/hostframe_app_test/hostframe_app-theme_message_before[webkit].png](e2e_playwright/__snapshots__/linux/hostframe_app_test/hostframe_app-theme_message_before[webkit].png)
- [e2e_playwright/__snapshots__/linux/hostframe_app_test/hostframe_app-toolbar_items[chromium].png](e2e_playwright/__snapshots__/linux/hostframe_app_test/hostframe_app-toolbar_items[chromium].png)
- [e2e_playwright/__snapshots__/linux/hostframe_app_test/hostframe_app-toolbar_items[webkit].png](e2e_playwright/__snapshots__/linux/hostframe_app_test/hostframe_app-toolbar_items[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_column_types_test/st_dataframe-interval_types[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_dataframe_column_types_test/st_dataframe-interval_types[dark_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-area_chart_column[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-area_chart_column[dark_theme-chromium].png)
- [e2e_playwright/basic_app.py](e2e_playwright/basic_app.py)
- [e2e_playwright/basic_app_test.py](e2e_playwright/basic_app_test.py)
- [e2e_playwright/config_static_serving.py](e2e_playwright/config_static_serving.py)
- [e2e_playwright/config_static_serving_test.py](e2e_playwright/config_static_serving_test.py)
- [e2e_playwright/conftest.py](e2e_playwright/conftest.py)
- [e2e_playwright/forward_msg_cache.py](e2e_playwright/forward_msg_cache.py)
- [e2e_playwright/forward_msg_cache_test.py](e2e_playwright/forward_msg_cache_test.py)
- [e2e_playwright/hostframe_app.py](e2e_playwright/hostframe_app.py)
- [e2e_playwright/hostframe_app_test.py](e2e_playwright/hostframe_app_test.py)
- [e2e_playwright/load_testing/test_load.py](e2e_playwright/load_testing/test_load.py)
- [e2e_playwright/multipage_apps/mpa_v2_custom_theme_test.py](e2e_playwright/multipage_apps/mpa_v2_custom_theme_test.py)
- [e2e_playwright/pytest.ini](e2e_playwright/pytest.ini)
- [e2e_playwright/shared/git_utils.py](e2e_playwright/shared/git_utils.py)
- [e2e_playwright/shared/performance.py](e2e_playwright/shared/performance.py)
- [e2e_playwright/st_context.py](e2e_playwright/st_context.py)
- [e2e_playwright/st_context_test.py](e2e_playwright/st_context_test.py)
- [e2e_playwright/st_dialog.py](e2e_playwright/st_dialog.py)
- [e2e_playwright/st_dialog_test.py](e2e_playwright/st_dialog_test.py)
- [e2e_playwright/st_fragment_key_rerun.py](e2e_playwright/st_fragment_key_rerun.py)
- [e2e_playwright/st_fragment_key_rerun_fast_reruns_disabled.py](e2e_playwright/st_fragment_key_rerun_fast_reruns_disabled.py)
- [e2e_playwright/st_fragment_key_rerun_fast_reruns_disabled_test.py](e2e_playwright/st_fragment_key_rerun_fast_reruns_disabled_test.py)
- [e2e_playwright/st_fragment_key_rerun_test.py](e2e_playwright/st_fragment_key_rerun_test.py)
- [e2e_playwright/st_query_params.py](e2e_playwright/st_query_params.py)
- [e2e_playwright/st_query_params_test.py](e2e_playwright/st_query_params_test.py)
- [e2e_playwright/st_status.py](e2e_playwright/st_status.py)
- [e2e_playwright/st_status_test.py](e2e_playwright/st_status_test.py)
- [e2e_playwright/web_server.py](e2e_playwright/web_server.py)
- [e2e_playwright/web_server_test.py](e2e_playwright/web_server_test.py)
- [e2e_playwright/websocket_disconnect.py](e2e_playwright/websocket_disconnect.py)
- [e2e_playwright/websocket_disconnect_test.py](e2e_playwright/websocket_disconnect_test.py)
- [e2e_playwright/websocket_reconnects.py](e2e_playwright/websocket_reconnects.py)
- [e2e_playwright/websocket_reconnects_test.py](e2e_playwright/websocket_reconnects_test.py)
- [frontend/lib/src/components/elements/Dialog/Dialog.test.tsx](frontend/lib/src/components/elements/Dialog/Dialog.test.tsx)
- [frontend/lib/src/components/elements/Dialog/Dialog.tsx](frontend/lib/src/components/elements/Dialog/Dialog.tsx)
- [lib/streamlit/elements/dialog_decorator.py](lib/streamlit/elements/dialog_decorator.py)
- [lib/streamlit/elements/lib/dialog.py](lib/streamlit/elements/lib/dialog.py)
- [lib/streamlit/elements/lib/mutable_status_container.py](lib/streamlit/elements/lib/mutable_status_container.py)
- [lib/streamlit/runtime/context.py](lib/streamlit/runtime/context.py)
- [lib/streamlit/runtime/fragment.py](lib/streamlit/runtime/fragment.py)
- [lib/streamlit/runtime/pages_manager.py](lib/streamlit/runtime/pages_manager.py)
- [lib/streamlit/runtime/parallel_coordinator.py](lib/streamlit/runtime/parallel_coordinator.py)
- [lib/streamlit/runtime/scriptrunner/__init__.py](lib/streamlit/runtime/scriptrunner/__init__.py)
- [lib/streamlit/runtime/scriptrunner/script_runner.py](lib/streamlit/runtime/scriptrunner/script_runner.py)
- [lib/streamlit/runtime/scriptrunner_utils/script_requests.py](lib/streamlit/runtime/scriptrunner_utils/script_requests.py)
- [lib/streamlit/runtime/scriptrunner_utils/script_run_context.py](lib/streamlit/runtime/scriptrunner_utils/script_run_context.py)
- [lib/streamlit/runtime/scriptrunner_utils/script_run_context_attr.py](lib/streamlit/runtime/scriptrunner_utils/script_run_context_attr.py)
- [lib/streamlit/runtime/state/__init__.py](lib/streamlit/runtime/state/__init__.py)
- [lib/streamlit/runtime/state/common.py](lib/streamlit/runtime/state/common.py)
- [lib/streamlit/runtime/state/query_params.py](lib/streamlit/runtime/state/query_params.py)
- [lib/streamlit/runtime/state/query_params_proxy.py](lib/streamlit/runtime/state/query_params_proxy.py)
- [lib/streamlit/runtime/state/safe_session_state.py](lib/streamlit/runtime/state/safe_session_state.py)
- [lib/streamlit/runtime/state/session_state.py](lib/streamlit/runtime/state/session_state.py)
- [lib/streamlit/runtime/state/widgets.py](lib/streamlit/runtime/state/widgets.py)
- [lib/streamlit/source_util.py](lib/streamlit/source_util.py)
- [lib/tests/streamlit/runtime/context_test.py](lib/tests/streamlit/runtime/context_test.py)
- [lib/tests/streamlit/runtime/fragment_test.py](lib/tests/streamlit/runtime/fragment_test.py)
- [lib/tests/streamlit/runtime/pages_manager_test.py](lib/tests/streamlit/runtime/pages_manager_test.py)
- [lib/tests/streamlit/runtime/scriptrunner/script_runner_test.py](lib/tests/streamlit/runtime/scriptrunner/script_runner_test.py)
- [lib/tests/streamlit/runtime/scriptrunner_utils/script_requests_test.py](lib/tests/streamlit/runtime/scriptrunner_utils/script_requests_test.py)
- [lib/tests/streamlit/runtime/scriptrunner_utils/script_run_context_test.py](lib/tests/streamlit/runtime/scriptrunner_utils/script_run_context_test.py)
- [lib/tests/streamlit/runtime/state/query_params_proxy_test.py](lib/tests/streamlit/runtime/state/query_params_proxy_test.py)
- [lib/tests/streamlit/runtime/state/query_params_test.py](lib/tests/streamlit/runtime/state/query_params_test.py)
- [lib/tests/streamlit/runtime/state/session_state_test.py](lib/tests/streamlit/runtime/state/session_state_test.py)
- [lib/tests/streamlit/runtime/state/widgets_test.py](lib/tests/streamlit/runtime/state/widgets_test.py)
- [lib/tests/streamlit/source_util_test.py](lib/tests/streamlit/source_util_test.py)
- [lib/tests/streamlit/typing/context_types.py](lib/tests/streamlit/typing/context_types.py)
- [lib/tests/streamlit/typing/user_types.py](lib/tests/streamlit/typing/user_types.py)
- [proto/streamlit/proto/ClientState.proto](proto/streamlit/proto/ClientState.proto)

</details>



## Purpose and Scope
This page details Streamlit's session and state management architecture. It covers the core `SessionState` dictionary, thread-safe access via `SafeSessionState`, widget state persistence (`WStates`, `Serialized`, `Value`), the URL query parameters proxy (`QueryParams` and `QueryParamsProxy`), and the runtime execution context (`st.context`).

---

## 1. Session State Architecture (`SessionState` & `SafeSessionState`)

Streamlit provides a dictionary-like interface via `st.session_state` that persists state across script reruns for a given user session. The underlying container is implemented by `SessionState` in `lib/streamlit/runtime/state/session_state.py`, while safe, context-aware access across threads is governed by `SafeSessionState` in `lib/streamlit/runtime/state/safe_session_state.py`.

```mermaid
graph TD
    subcode ["Code Entity Space"]
        A["ScriptRunContext"] --> B["SafeSessionState"]
        B --> C["SessionState"]
        C --> D["Dict[str, Any]"]
    end
    subnat ["Natural Language Space"]
        AA["Active Script Thread"] --> BB["Thread-Safe Wrapper"]
        BB --> CC["Core State Storage"]
        CC --> DD["Persisted Variables"]
    end

    A -.-> AA
    B -.-> BB
    C -.-> CC
    D -.-> DD
```
*Sources: `lib/streamlit/runtime/state/session_state.py:1-211`*, `lib/streamlit/runtime/scriptrunner_utils/script_run_context.py:1-186`

`SafeSessionState` intercepts calls to `st.session_state` attributes and items, verifying that the caller resides within a valid `ScriptRunContext` (`lib/streamlit/runtime/scriptrunner_utils/script_run_context.py`). This prevents race conditions and ensures isolation between concurrent client sessions managed by the `Runtime`.

Sources: `lib/streamlit/runtime/state/session_state.py:1-211`, `lib/streamlit/runtime/scriptrunner_utils/script_run_context.py:1-186`

---

## 2. Widget State Serialization & `WStates`

Widget values and user-defined session state values are reconciled during script startup and rerun cycles. The `WStates` class manages widget states in either deserialized (`Value`) or serialized (`Serialized`) protobuf forms (`lib/streamlit/runtime/state/session_state.py`).

```mermaid
graph TD
    subcode ["Serialization Flow"]
        WS["WidgetStatesProto"] -->|set_widget_from_proto| WSS["WStates"]
        WSS -->|Deserialize on access| Val["Value / Serialized"]
        Val --> Metadata["WidgetMetadata"]
    end
```
*Sources: `lib/streamlit/runtime/state/session_state.py:140-211`*

When a widget updates in the frontend, its state is sent via `WidgetStates` protocol buffers. `WStates.__getitem__` lazy-deserializes values using associated `WidgetMetadata` entry points (such as custom deserializers for JSON or array fields).

Sources: `lib/streamlit/runtime/state/session_state.py:140-211`, `lib/tests/streamlit/runtime/state/session_state_test.py:1-201`

---

## 3. Query Parameters Proxy (`QueryParams` & `QueryParamsProxy`)

Streamlit allows reading and writing URL query parameters via `st.query_params`. This is implemented via `QueryParams` and exposed safely through `QueryParamsProxy` (`lib/streamlit/runtime/state/query_params.py`).

```mermaid
graph TD
    subcode ["Query Params Routing"]
        QP["QueryParamsProxy"] -->|Proxy Delegation| Q Core["QueryParams"]
        Q Core -->|URL Sync| Browser["Browser URL State"]
    end
```
*Sources: `lib/streamlit/runtime/state/session_state.py:75-80`*

The proxy pattern ensures that modifications to query parameters during script execution correctly queue delta messages to update the browser URL without requiring manual string parsing or full page reloads.

Sources: `lib/streamlit/runtime/state/session_state.py:75-80`, `lib/streamlit/runtime/scriptrunner_utils/script_run_context.py:1-186`

---

## 4. Execution Context (`st.context`)

Metadata regarding the current user session, such as headers, user info, and network context, is exposed via `st.context`. This is backed by context structures populated during session initialization in `ScriptRunContext` (`lib/streamlit/runtime/scriptrunner_utils/script_run_context.py`).

Sources: `lib/streamlit/runtime/scriptrunner_utils/script_run_context.py:1-186`

---

# Page: Widget State Synchronization

# Widget State Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/__snapshots__/linux/st_form_test/st_form-content_width[chromium].png](e2e_playwright/__snapshots__/linux/st_form_test/st_form-content_width[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_form_test/st_form-height_container[chromium].png](e2e_playwright/__snapshots__/linux/st_form_test/st_form-height_container[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_form_test/st_form-height_container[firefox].png](e2e_playwright/__snapshots__/linux/st_form_test/st_form-height_container[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_form_test/st_form-height_container[webkit].png](e2e_playwright/__snapshots__/linux/st_form_test/st_form-height_container[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_form_test/st_form-submit_button_just_help[chromium].png](e2e_playwright/__snapshots__/linux/st_form_test/st_form-submit_button_just_help[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_form_test/st_form-with_dataframe_toolbar[chromium].png](e2e_playwright/__snapshots__/linux/st_form_test/st_form-with_dataframe_toolbar[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_form_test/st_form-with_dataframe_toolbar[firefox].png](e2e_playwright/__snapshots__/linux/st_form_test/st_form-with_dataframe_toolbar[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_form_test/st_form-with_dataframe_toolbar[webkit].png](e2e_playwright/__snapshots__/linux/st_form_test/st_form-with_dataframe_toolbar[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_select_slider_test/st_select_slider-dynamic_updated[chromium].png](e2e_playwright/__snapshots__/linux/st_select_slider_test/st_select_slider-dynamic_updated[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_select_slider_test/st_select_slider-dynamic_updated[webkit].png](e2e_playwright/__snapshots__/linux/st_select_slider_test/st_select_slider-dynamic_updated[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_select_slider_test/st_select_slider-markdown_in_options[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_select_slider_test/st_select_slider-markdown_in_options[dark_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_select_slider_test/st_select_slider-markdown_in_options[dark_theme-firefox].png](e2e_playwright/__snapshots__/linux/st_select_slider_test/st_select_slider-markdown_in_options[dark_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/st_select_slider_test/st_select_slider-markdown_in_options[light_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_select_slider_test/st_select_slider-markdown_in_options[light_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_select_slider_test/st_select_slider-markdown_in_options[light_theme-firefox].png](e2e_playwright/__snapshots__/linux/st_select_slider_test/st_select_slider-markdown_in_options[light_theme-firefox].png)
- [e2e_playwright/bidi_components/basics_test.py](e2e_playwright/bidi_components/basics_test.py)
- [e2e_playwright/shared/input_utils.py](e2e_playwright/shared/input_utils.py)
- [e2e_playwright/st_dialog.py](e2e_playwright/st_dialog.py)
- [e2e_playwright/st_dialog_test.py](e2e_playwright/st_dialog_test.py)
- [e2e_playwright/st_form.py](e2e_playwright/st_form.py)
- [e2e_playwright/st_form_test.py](e2e_playwright/st_form_test.py)
- [e2e_playwright/st_fragment_key_rerun.py](e2e_playwright/st_fragment_key_rerun.py)
- [e2e_playwright/st_fragment_key_rerun_fast_reruns_disabled.py](e2e_playwright/st_fragment_key_rerun_fast_reruns_disabled.py)
- [e2e_playwright/st_fragment_key_rerun_fast_reruns_disabled_test.py](e2e_playwright/st_fragment_key_rerun_fast_reruns_disabled_test.py)
- [e2e_playwright/st_fragment_key_rerun_test.py](e2e_playwright/st_fragment_key_rerun_test.py)
- [e2e_playwright/st_select_slider.py](e2e_playwright/st_select_slider.py)
- [e2e_playwright/st_select_slider_test.py](e2e_playwright/st_select_slider_test.py)
- [e2e_playwright/st_slider.py](e2e_playwright/st_slider.py)
- [e2e_playwright/st_slider_test.py](e2e_playwright/st_slider_test.py)
- [e2e_playwright/st_status.py](e2e_playwright/st_status.py)
- [e2e_playwright/st_status_test.py](e2e_playwright/st_status_test.py)
- [frontend/lib/src/WidgetStateManager.test.ts](frontend/lib/src/WidgetStateManager.test.ts)
- [frontend/lib/src/WidgetStateManager.ts](frontend/lib/src/WidgetStateManager.ts)
- [frontend/lib/src/components/core/FormsContext.tsx](frontend/lib/src/components/core/FormsContext.tsx)
- [frontend/lib/src/components/elements/Dialog/Dialog.test.tsx](frontend/lib/src/components/elements/Dialog/Dialog.test.tsx)
- [frontend/lib/src/components/elements/Dialog/Dialog.tsx](frontend/lib/src/components/elements/Dialog/Dialog.tsx)
- [frontend/lib/src/components/elements/PlotlyChart/utils.test.ts](frontend/lib/src/components/elements/PlotlyChart/utils.test.ts)
- [frontend/lib/src/components/widgets/Form/Form.test.tsx](frontend/lib/src/components/widgets/Form/Form.test.tsx)
- [frontend/lib/src/components/widgets/Form/Form.tsx](frontend/lib/src/components/widgets/Form/Form.tsx)
- [frontend/lib/src/components/widgets/Form/styled-components.ts](frontend/lib/src/components/widgets/Form/styled-components.ts)
- [frontend/lib/src/components/widgets/Slider/Slider.test.tsx](frontend/lib/src/components/widgets/Slider/Slider.test.tsx)
- [frontend/lib/src/components/widgets/Slider/Slider.tsx](frontend/lib/src/components/widgets/Slider/Slider.tsx)
- [frontend/lib/src/hooks/useBasicWidgetState.test.ts](frontend/lib/src/hooks/useBasicWidgetState.test.ts)
- [frontend/lib/src/hooks/useBasicWidgetState.ts](frontend/lib/src/hooks/useBasicWidgetState.ts)
- [frontend/lib/src/hooks/useQueryParamBinding.test.ts](frontend/lib/src/hooks/useQueryParamBinding.test.ts)
- [frontend/lib/src/hooks/useQueryParamBinding.ts](frontend/lib/src/hooks/useQueryParamBinding.ts)
- [frontend/lib/src/hooks/useWidgetManagerElementState.test.tsx](frontend/lib/src/hooks/useWidgetManagerElementState.test.tsx)
- [frontend/lib/src/hooks/useWidgetManagerElementState.tsx](frontend/lib/src/hooks/useWidgetManagerElementState.tsx)
- [lib/streamlit/elements/dialog_decorator.py](lib/streamlit/elements/dialog_decorator.py)
- [lib/streamlit/elements/lib/dialog.py](lib/streamlit/elements/lib/dialog.py)
- [lib/streamlit/elements/lib/mutable_status_container.py](lib/streamlit/elements/lib/mutable_status_container.py)
- [lib/streamlit/runtime/fragment.py](lib/streamlit/runtime/fragment.py)
- [lib/streamlit/runtime/pages_manager.py](lib/streamlit/runtime/pages_manager.py)
- [lib/streamlit/runtime/parallel_coordinator.py](lib/streamlit/runtime/parallel_coordinator.py)
- [lib/streamlit/runtime/scriptrunner/__init__.py](lib/streamlit/runtime/scriptrunner/__init__.py)
- [lib/streamlit/runtime/scriptrunner/script_runner.py](lib/streamlit/runtime/scriptrunner/script_runner.py)
- [lib/streamlit/runtime/scriptrunner_utils/script_requests.py](lib/streamlit/runtime/scriptrunner_utils/script_requests.py)
- [lib/streamlit/runtime/scriptrunner_utils/script_run_context.py](lib/streamlit/runtime/scriptrunner_utils/script_run_context.py)
- [lib/streamlit/runtime/scriptrunner_utils/script_run_context_attr.py](lib/streamlit/runtime/scriptrunner_utils/script_run_context_attr.py)
- [lib/streamlit/runtime/state/__init__.py](lib/streamlit/runtime/state/__init__.py)
- [lib/streamlit/runtime/state/common.py](lib/streamlit/runtime/state/common.py)
- [lib/streamlit/runtime/state/safe_session_state.py](lib/streamlit/runtime/state/safe_session_state.py)
- [lib/streamlit/runtime/state/session_state.py](lib/streamlit/runtime/state/session_state.py)
- [lib/streamlit/runtime/state/widgets.py](lib/streamlit/runtime/state/widgets.py)
- [lib/streamlit/source_util.py](lib/streamlit/source_util.py)
- [lib/tests/streamlit/runtime/fragment_test.py](lib/tests/streamlit/runtime/fragment_test.py)
- [lib/tests/streamlit/runtime/pages_manager_test.py](lib/tests/streamlit/runtime/pages_manager_test.py)
- [lib/tests/streamlit/runtime/scriptrunner/script_runner_test.py](lib/tests/streamlit/runtime/scriptrunner/script_runner_test.py)
- [lib/tests/streamlit/runtime/scriptrunner_utils/script_requests_test.py](lib/tests/streamlit/runtime/scriptrunner_utils/script_requests_test.py)
- [lib/tests/streamlit/runtime/scriptrunner_utils/script_run_context_test.py](lib/tests/streamlit/runtime/scriptrunner_utils/script_run_context_test.py)
- [lib/tests/streamlit/runtime/state/session_state_test.py](lib/tests/streamlit/runtime/state/session_state_test.py)
- [lib/tests/streamlit/runtime/state/widgets_test.py](lib/tests/streamlit/runtime/state/widgets_test.py)
- [lib/tests/streamlit/source_util_test.py](lib/tests/streamlit/source_util_test.py)
- [lib/tests/streamlit/typing/select_slider_types.py](lib/tests/streamlit/typing/select_slider_types.py)
- [lib/tests/streamlit/typing/slider_types.py](lib/tests/streamlit/typing/slider_types.py)
- [proto/streamlit/proto/Slider.proto](proto/streamlit/proto/Slider.proto)

</details>



## Purpose and Scope
This page details how user interactions in the Streamlit frontend synchronize state changes with the backend Python runtime. It covers the frontend `WidgetStateManager`, backend `WStates` and `WidgetMetadata` classes, state coalescing mechanisms, the forms context system, and the `useBasicWidgetState` React hooks.

---

## 1. Frontend State Architecture: `WidgetStateManager`

The frontend state management layer is anchored by `WidgetStateManager`, defined in `frontend/lib/src/WidgetStateManager.ts` [frontend/lib/src/WidgetStateManager.ts:1](). It tracks all active widget values, handles provenance via `Source` objects [frontend/lib/src/WidgetStateManager.ts:47](), and dispatches changes back to the Python backend.

### Key Concepts
* **`Source`**: Encapsulates provenance (`fromUser: boolean`) and delivery instructions (`triggerRerun?: boolean`) [frontend/lib/src/WidgetStateManager.ts:47]().
* **`WidgetUpdate`**: Extends `Source` with layout scope identifiers (`formId`, `fragmentId`) to specify where a rerun should target [frontend/lib/src/WidgetStateManager.ts:93]().
* **`FormsData`**: Tracks unsubmitted changes, active file uploads, and submit buttons across forms [frontend/lib/src/WidgetStateManager.ts:134]().

```mermaid
graph TD
    "WidgetComponent"["Widget Component (e.g. Slider.tsx)"] -->|Calls hook| "useBasicWidgetState"["useBasicWidgetState.ts"]
    "useBasicWidgetState" -->|Invokes method| "WidgetStateManager"["WidgetStateManager.ts"]
    "WidgetStateManager" -->|Updates local dict| "WidgetStateDict"["WidgetStateDict"]
    "WidgetStateManager" -->|Evaluates| "shouldTriggerRerun"["shouldTriggerRerun()"]
    "shouldTriggerRerun" -->|If true, sends back message| "ConnectionManager"["ConnectionManager / WebSocket"]

    sub-sources["Sources: frontend/lib/src/WidgetStateManager.ts"]
```
*Sources: [frontend/lib/src/WidgetStateManager.ts:1](), [frontend/lib/src/hooks/useBasicWidgetState.ts:1]()*

---

## 2. Backend State Representation: `WStates` and `WidgetMetadata`

On the backend, widget values received from the client are stored inside `WStates` (a mapping of widget IDs to states) and governed by `WidgetMetadata` [lib/streamlit/runtime/state/session_state.py:156]().

### `WState` and `WStates`
Widget values can reside in two forms: deserialized in-memory Python objects (`Value`) or raw protobuf messages (`Serialized`) [lib/streamlit/runtime/state/session_state.py:140](). Accessing a value via `WStates.__getitem__` automatically triggers deserialization using the associated `WidgetMetadata` parser [lib/streamlit/runtime/state/session_state.py:169]().

```mermaid
classDiagram
    class WStates {
        +dict states
        +dict widget_metadata
        +__getitem__(k)
        +set_widget_from_proto(value)
        +set_from_value(k, value)
    }
    class WState {
        <<union>>
        Value
        Serialized
    }
    class WidgetMetadata {
        +str id
        +Callable deserializer
        +Callable serializer
        +str value_type
        +str bind
    }
    WStates --> WState : "stores"
    WStates --> WidgetMetadata : "governed by"

    sub-sources["Sources: lib/streamlit/runtime/state/session_state.py, lib/streamlit/runtime/state/common.py"]
```
*Sources: [lib/streamlit/runtime/state/session_state.py:156](), [lib/streamlit/runtime/state/common.py:1]()*, [lib/streamlit/runtime/state/session_state.py:140]()

---

## 3. State Coalescing & Request Lifecycles

When multiple widget updates or trigger events arrive in quick succession (e.g., rapid slider dragging or concurrent button clicks), Streamlit coalesces them before executing the script run [lib/streamlit/runtime/scriptrunner_utils/script_requests.py:1]().

Functions like `_coalesce_replay_trigger_states` and `_coalesce_replay_trigger_values` manage duplicate or obsolete inputs to ensure the runtime executes against the latest consistent client state [lib/streamlit/runtime/state/session_state.py:53]().

```mermaid
sequenceDiagram
    participant Client as "Browser Client"
    participant Server as "Web Server / WebSocket"
    participant Requests as "ScriptRequests"
    participant Runner as "ScriptRunner"

    Client->>Server: "ForwardMsg / WidgetStates"
    Server->>Requests: "Enqueue request (RerunData)"
    Note over Requests: Coalesce pending triggers & values
    Requests->>Runner: "Request script rerun"
    Runner->>Runner: "Execute script with new WStates"

    sub-sources["Sources: lib/streamlit/runtime/scriptrunner_utils/script_requests.py, lib/streamlit/runtime/script_runner.py"]
```
*Sources: [lib/streamlit/runtime/scriptrunner_utils/script_requests.py:1](), [lib/streamlit/runtime/scriptrunner/script_runner.py:1]()*

---

## 4. Forms Context & Batching

Widgets contained within an `st.form` block behave differently from top-level widgets: their updates are buffered locally in the frontend and are not transmitted to the backend until a form submit button is clicked.

### Forms Implementation Details
* **`FormsContext`**: React context tracking the active form ID and registration state [frontend/lib/src/components/core/FormsContext.tsx:1]().
* **`Form.tsx`**: Renders the container, captures form submission events, and flushes all pending widget values for that `formId` in a single batch request via `WidgetStateManager` [frontend/lib/src/components/widgets/Form/Form.tsx:1]().

```mermaid
graph TD
    "FormWidget"["Widget inside st.form"] -->|Calls setXValue with formId| "WidgetStateManager"["WidgetStateManager.ts"]
    "WidgetStateManager" -->|Buffers in formsWithPendingChanges| "FormsData"["FormsData"]
    "User"["User clicks st.form_submit_button"] --> "Form.tsx"["Form.tsx"]
    "Form.tsx" -->|Flushes all buffered updates| "WidgetStateManager"
    "WidgetStateManager" -->|Sends batch message| "ConnectionManager"

    sub-sources["Sources: frontend/lib/src/components/core/FormsContext.tsx, frontend/lib/src/components/widgets/Form/Form.tsx"]
```
*Sources: [frontend/lib/src/components/core/FormsContext.tsx:1](), [frontend/lib/src/components/widgets/Form/Form.tsx:1]()*

---

## 5. React Hooks: `useBasicWidgetState`

Leaf widget components leverage custom hooks such as `useBasicWidgetState` to synchronize local React state with the global `WidgetStateManager` [frontend/lib/src/hooks/useBasicWidgetState.ts:1](). 

The hook abstracts registration, value retrieval, callback invocation, and change dispatching so individual widget components (e.g., `Slider.tsx`) only need to interact with a simple getter/setter interface.

*Sources: [frontend/lib/src/hooks/useBasicWidgetState.ts:1]()*, [frontend/lib/src/WidgetStateManager.ts:1]()

---

# Page: UI Elements & Rendering

# UI Elements & Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/__snapshots__/linux/st_markdown_test/st_markdown-unsafe_allow_html_with_help[webkit].png](e2e_playwright/__snapshots__/linux/st_markdown_test/st_markdown-unsafe_allow_html_with_help[webkit].png)
- [frontend/lib/src/components/core/Block/ElementContainer.test.tsx](frontend/lib/src/components/core/Block/ElementContainer.test.tsx)
- [frontend/lib/src/components/core/Block/ElementContainer.tsx](frontend/lib/src/components/core/Block/ElementContainer.tsx)
- [frontend/lib/src/components/core/Block/ElementContainerConfig.test.ts](frontend/lib/src/components/core/Block/ElementContainerConfig.test.ts)
- [frontend/lib/src/components/core/Block/ElementContainerConfig.ts](frontend/lib/src/components/core/Block/ElementContainerConfig.ts)
- [frontend/lib/src/components/core/Block/ElementNodeRenderer.test.tsx](frontend/lib/src/components/core/Block/ElementNodeRenderer.test.tsx)
- [frontend/lib/src/components/core/Block/ElementNodeRenderer.tsx](frontend/lib/src/components/core/Block/ElementNodeRenderer.tsx)
- [frontend/lib/src/components/elements/Help/Help.test.tsx](frontend/lib/src/components/elements/Help/Help.test.tsx)
- [frontend/lib/src/components/elements/Help/Help.tsx](frontend/lib/src/components/elements/Help/Help.tsx)
- [frontend/lib/src/components/elements/Help/styled-components.ts](frontend/lib/src/components/elements/Help/styled-components.ts)
- [frontend/lib/src/components/elements/Markdown/Markdown.test.tsx](frontend/lib/src/components/elements/Markdown/Markdown.test.tsx)
- [frontend/lib/src/components/elements/Markdown/Markdown.tsx](frontend/lib/src/components/elements/Markdown/Markdown.tsx)
- [frontend/lib/src/components/shared/TooltipIcon/TooltipIcon.tsx](frontend/lib/src/components/shared/TooltipIcon/TooltipIcon.tsx)
- [frontend/lib/src/components/widgets/BaseWidget/WidgetLabelHelpIcon.tsx](frontend/lib/src/components/widgets/BaseWidget/WidgetLabelHelpIcon.tsx)
- [lib/streamlit/__init__.py](lib/streamlit/__init__.py)
- [lib/streamlit/cursor.py](lib/streamlit/cursor.py)
- [lib/streamlit/delta_generator.py](lib/streamlit/delta_generator.py)
- [lib/streamlit/elements/alert.py](lib/streamlit/elements/alert.py)
- [lib/streamlit/elements/heading.py](lib/streamlit/elements/heading.py)
- [lib/streamlit/elements/json.py](lib/streamlit/elements/json.py)
- [lib/streamlit/elements/markdown.py](lib/streamlit/elements/markdown.py)
- [lib/streamlit/elements/progress.py](lib/streamlit/elements/progress.py)
- [lib/streamlit/elements/spinner.py](lib/streamlit/elements/spinner.py)
- [lib/streamlit/elements/text.py](lib/streamlit/elements/text.py)
- [lib/streamlit/elements/write.py](lib/streamlit/elements/write.py)
- [lib/streamlit/logger.py](lib/streamlit/logger.py)
- [lib/streamlit/string_util.py](lib/streamlit/string_util.py)
- [lib/streamlit/type_util.py](lib/streamlit/type_util.py)
- [lib/tests/streamlit/cursor_test.py](lib/tests/streamlit/cursor_test.py)
- [lib/tests/streamlit/delta_generator_test.py](lib/tests/streamlit/delta_generator_test.py)
- [lib/tests/streamlit/elements/alert_test.py](lib/tests/streamlit/elements/alert_test.py)
- [lib/tests/streamlit/elements/heading_test.py](lib/tests/streamlit/elements/heading_test.py)
- [lib/tests/streamlit/elements/markdown_test.py](lib/tests/streamlit/elements/markdown_test.py)
- [lib/tests/streamlit/elements/progress_test.py](lib/tests/streamlit/elements/progress_test.py)
- [lib/tests/streamlit/logger_test.py](lib/tests/streamlit/logger_test.py)
- [lib/tests/streamlit/spinner_test.py](lib/tests/streamlit/spinner_test.py)
- [lib/tests/streamlit/streamlit_test.py](lib/tests/streamlit/streamlit_test.py)
- [lib/tests/streamlit/string_util_test.py](lib/tests/streamlit/string_util_test.py)
- [lib/tests/streamlit/type_util_test.py](lib/tests/streamlit/type_util_test.py)
- [lib/tests/streamlit/write_test.py](lib/tests/streamlit/write_test.py)
- [proto/streamlit/proto/ArrowData.proto](proto/streamlit/proto/ArrowData.proto)
- [proto/streamlit/proto/AuthRedirect.proto](proto/streamlit/proto/AuthRedirect.proto)
- [proto/streamlit/proto/BidiComponent.proto](proto/streamlit/proto/BidiComponent.proto)
- [proto/streamlit/proto/Common.proto](proto/streamlit/proto/Common.proto)
- [proto/streamlit/proto/Element.proto](proto/streamlit/proto/Element.proto)
- [proto/streamlit/proto/Progress.proto](proto/streamlit/proto/Progress.proto)
- [proto/streamlit/proto/WidgetStates.proto](proto/streamlit/proto/WidgetStates.proto)

</details>



This page documents the complete high-level pipeline for creating, transmitting, and rendering UI elements in Streamlit. Elements flow from Python API calls through type detection, protobuf marshalling, WebSocket transmission, and frontend rendering via `ElementNodeRenderer.tsx` [frontend/lib/src/components/core/Block/ElementNodeRenderer.tsx:17-73]().

As a PARENT page, this section provides an architectural overview of Streamlit's UI element subsystems. For deep technical details, refer to the child pages linked below.

**Child Pages:**
- [Element System & st.write](#6.1) — `st.write` type dispatch, type utility modules, text/markdown/alert/code/json/html elements, and the element creation pipeline.
- [Chart Components](#6.2) — Vega-Lite/Altair, Plotly, PyDeck, GraphViz, Matplotlib charts, metrics, and chart interactivity.
- [Layout System](#6.3) — Columns, containers, tabs, expanders, popovers, block rendering, layout styles, and status containers.
- [Media, Images & Tables](#6.4) — `st.image`, `st.pyplot`, audio/video handling, `st.table`, and iframe/HTML embedding.

---

## Element Creation and Transmission Pipeline

UI elements originate from calls to `DeltaGenerator` methods or top-level `st.*` functions [lib/streamlit/__init__.py:75-116](). These methods compose protobuf messages and enqueue them onto the backend's message queue for transmission to the frontend WebSocket client.

Title: "UI Element Creation and Transmission Pipeline"
```mermaid
graph TD
    "UserScript" ["User Script: st.write(data)"] --> "DGMethod" ["DeltaGenerator Method: self.dg.write()"]
    "DGMethod" --> "TypeDispatch" ["Type Detection: type_util.is_type()"]
    "TypeDispatch" --> "MixinMethod" ["Mixin Method: WriteMixin.write()"]
    
    "MixinMethod" --> "Markdown" ["MarkdownMixin.markdown()"]
    "MixinMethod" --> "Dataframe" ["ArrowMixin.dataframe()"]
    "MixinMethod" --> "Chart" ["VegaChartsMixin.altair_chart()"]
    
    "Markdown" --> "MarshallMD" ["marshall_markdown()"]
    "Dataframe" --> "MarshallArrow" ["marshall_arrow()"]
    "Chart" --> "MarshallVega" ["_marshall_chart_data()"]
    
    "MarshallMD" --> "Proto1" ["MarkdownProto"]
    "MarshallArrow" --> "Proto2" ["ArrowProto"]
    "MarshallVega" --> "Proto3" ["ArrowVegaLiteChartProto"]
    
    "Proto1" --> "Enqueue" ["DeltaGenerator._enqueue()"]
    "Proto2" --> "Enqueue"
    "Proto3" --> "Enqueue"
    
    "Enqueue" --> "ForwardMsg" ["ForwardMsg wrapper"]
    "ForwardMsg" --> "Queue" ["ForwardMsgQueue"]
    "Queue" --> "WebSocket" ["WebSocket send"]
    "WebSocket" --> "Frontend" ["Frontend ElementNodeRenderer.tsx"]
```

Sources: [lib/streamlit/delta_generator.py:48-110](), [lib/streamlit/elements/write.py:69-182](), [frontend/lib/src/components/core/Block/ElementNodeRenderer.tsx:17-73]()

---

## 6.1 Element System & `st.write`

The core element system relies on `DeltaGenerator` mixin classes defined in `lib/streamlit/delta_generator.py` [lib/streamlit/delta_generator.py:48-110]() and specialized element modules like `write.py`, `markdown.py`, and `json.py`. The `st.write()` function acts as a polymorphic dispatcher, inspecting input types via `type_util` [lib/streamlit/type_util.py:99-122]() and routing objects to the appropriate rendering mixin.

For comprehensive details on type dispatching, string cleaning, text/alert/code/json elements, and the underlying element creation pipeline, see [Element System & st.write](#6.1).

Sources: [lib/streamlit/delta_generator.py:48-110](), [lib/streamlit/elements/write.py:69-182](), [lib/streamlit/type_util.py:99-122]()

---

## 6.2 Chart Components

Streamlit supports a wide array of visualization libraries by converting Python chart objects (such as Altair charts, Plotly figures, PyDeck decks, GraphViz diagrams, and Matplotlib plots) into specialized protobuf messages (`ArrowVegaLiteChart`, `PlotlyChart`, `DeckGlJsonChart`, `GraphVizChart`) [frontend/lib/src/components/core/Block/ElementNodeRenderer.tsx:35-69](). Data is serialized and transmitted to corresponding React components on the frontend.

For details on data conversion, chart interactivity, and specific chart components, see [Chart Components](#6.2).

Sources: [lib/streamlit/type_util.py:181-200](), [frontend/lib/src/components/core/Block/ElementNodeRenderer.tsx:35-69]()

---

## 6.3 Layout System

Structural elements allow app authors to organize the visual hierarchy of the page. Containers, columns (`st.columns`), tabs (`st.tabs`), expanders (`st.expander`), popovers (`st.popover`), and status containers (`st.status`) are managed via `DeltaGenerator` block contexts. These structures determine how child elements are nested in the frontend render tree.

For details on block rendering, layout configuration, width/height settings, and status/toast containers, see [Layout System](#6.3).

Sources: [lib/streamlit/__init__.py:79-103](), [lib/streamlit/delta_generator.py:48-110]()

---

## 6.4 Media, Images & Tables

Media handling encompasses static images (`st.image`), matplotlib figure rendering (`st.pyplot`), audio and video streams (`st.audio`, `st.video`), static tabular displays (`st.table`), and raw HTML/iframe embedding (`st.html`, `st.iframe`). These elements marshall binary or markup payloads into transportable protobuf structures for frontend rendering.

For details on media streams, image processing, table serialization, and embedding rules, see [Media, Images & Tables](#6.4).

Sources: [frontend/lib/src/components/core/Block/ElementNodeRenderer.tsx:17-147]()

---

# Page: Element System & st.write

# Element System & st.write

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/__snapshots__/linux/st_alert_test/st_alert-latest_material_symbol[chromium].png](e2e_playwright/__snapshots__/linux/st_alert_test/st_alert-latest_material_symbol[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_alert_test/st_alert-latest_material_symbol[firefox].png](e2e_playwright/__snapshots__/linux/st_alert_test/st_alert-latest_material_symbol[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_alert_test/st_alert-latest_material_symbol[webkit].png](e2e_playwright/__snapshots__/linux/st_alert_test/st_alert-latest_material_symbol[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_code_test/st_code-columns[firefox].png](e2e_playwright/__snapshots__/linux/st_code_test/st_code-columns[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_code_test/st_code-height_container[firefox].png](e2e_playwright/__snapshots__/linux/st_code_test/st_code-height_container[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_code_test/st_code-width_content[chromium].png](e2e_playwright/__snapshots__/linux/st_code_test/st_code-width_content[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_code_test/st_code-width_content[firefox].png](e2e_playwright/__snapshots__/linux/st_code_test/st_code-width_content[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_code_test/st_code-width_content[webkit].png](e2e_playwright/__snapshots__/linux/st_code_test/st_code-width_content[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_code_test/st_code-width_pixels[chromium].png](e2e_playwright/__snapshots__/linux/st_code_test/st_code-width_pixels[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_code_test/st_code-width_pixels[firefox].png](e2e_playwright/__snapshots__/linux/st_code_test/st_code-width_pixels[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_code_test/st_code-width_pixels[webkit].png](e2e_playwright/__snapshots__/linux/st_code_test/st_code-width_pixels[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_code_test/st_code-width_stretch[chromium].png](e2e_playwright/__snapshots__/linux/st_code_test/st_code-width_stretch[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_code_test/st_code-width_stretch[firefox].png](e2e_playwright/__snapshots__/linux/st_code_test/st_code-width_stretch[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_code_test/st_code-width_stretch[webkit].png](e2e_playwright/__snapshots__/linux/st_code_test/st_code-width_stretch[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_heading_test/st_heading-wrap_false[chromium].png](e2e_playwright/__snapshots__/linux/st_heading_test/st_heading-wrap_false[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_heading_test/st_heading-wrap_false[firefox].png](e2e_playwright/__snapshots__/linux/st_heading_test/st_heading-wrap_false[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_heading_test/st_heading-wrap_false[webkit].png](e2e_playwright/__snapshots__/linux/st_heading_test/st_heading-wrap_false[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_html_test/st_html-file_str[chromium].png](e2e_playwright/__snapshots__/linux/st_html_test/st_html-file_str[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_html_test/st_html-file_str[firefox].png](e2e_playwright/__snapshots__/linux/st_html_test/st_html-file_str[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_html_test/st_html-style_tag_spacing[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_html_test/st_html-style_tag_spacing[dark_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_html_test/st_html-style_tag_spacing[dark_theme-firefox].png](e2e_playwright/__snapshots__/linux/st_html_test/st_html-style_tag_spacing[dark_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/st_html_test/st_html-style_tag_spacing[dark_theme-webkit].png](e2e_playwright/__snapshots__/linux/st_html_test/st_html-style_tag_spacing[dark_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/st_html_test/st_html-style_tag_spacing[light_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_html_test/st_html-style_tag_spacing[light_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_html_test/st_html-style_tag_spacing[light_theme-firefox].png](e2e_playwright/__snapshots__/linux/st_html_test/st_html-style_tag_spacing[light_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/st_html_test/st_html-style_tag_spacing[light_theme-webkit].png](e2e_playwright/__snapshots__/linux/st_html_test/st_html-style_tag_spacing[light_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/st_json_test/st_json-empty_dict[firefox].png](e2e_playwright/__snapshots__/linux/st_json_test/st_json-empty_dict[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_json_test/st_json-expanded_2[chromium].png](e2e_playwright/__snapshots__/linux/st_json_test/st_json-expanded_2[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_json_test/st_json-expanded_2[firefox].png](e2e_playwright/__snapshots__/linux/st_json_test/st_json-expanded_2[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_json_test/st_json-expanded_2[webkit].png](e2e_playwright/__snapshots__/linux/st_json_test/st_json-expanded_2[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_json_test/st_json-keep_bounds[firefox].png](e2e_playwright/__snapshots__/linux/st_json_test/st_json-keep_bounds[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_json_test/st_json-width_pixels[chromium].png](e2e_playwright/__snapshots__/linux/st_json_test/st_json-width_pixels[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_json_test/st_json-width_pixels[firefox].png](e2e_playwright/__snapshots__/linux/st_json_test/st_json-width_pixels[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_json_test/st_json-width_pixels[webkit].png](e2e_playwright/__snapshots__/linux/st_json_test/st_json-width_pixels[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_json_test/st_json-width_stretch[chromium].png](e2e_playwright/__snapshots__/linux/st_json_test/st_json-width_stretch[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_json_test/st_json-width_stretch[firefox].png](e2e_playwright/__snapshots__/linux/st_json_test/st_json-width_stretch[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_json_test/st_json-width_stretch[webkit].png](e2e_playwright/__snapshots__/linux/st_json_test/st_json-width_stretch[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_layouts_container_various_elements_test/st_layouts_container_various_elements-layout-horizontal-tabs[chromium].png](e2e_playwright/__snapshots__/linux/st_layouts_container_various_elements_test/st_layouts_container_various_elements-layout-horizontal-tabs[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_layouts_container_various_elements_test/st_layouts_container_various_elements-layout-horizontal-tabs[firefox].png](e2e_playwright/__snapshots__/linux/st_layouts_container_various_elements_test/st_layouts_container_various_elements-layout-horizontal-tabs[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_layouts_container_various_elements_test/st_layouts_container_various_elements-layout-horizontal-tabs[webkit].png](e2e_playwright/__snapshots__/linux/st_layouts_container_various_elements_test/st_layouts_container_various_elements-layout-horizontal-tabs[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_markdown_test/st_markdown-many_elements_in_one_block[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_markdown_test/st_markdown-many_elements_in_one_block[dark_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_markdown_test/st_markdown-many_elements_in_one_block[dark_theme-firefox].png](e2e_playwright/__snapshots__/linux/st_markdown_test/st_markdown-many_elements_in_one_block[dark_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/st_markdown_test/st_markdown-many_elements_in_one_block[dark_theme-webkit].png](e2e_playwright/__snapshots__/linux/st_markdown_test/st_markdown-many_elements_in_one_block[dark_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/st_markdown_test/st_markdown-many_elements_in_one_block[light_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_markdown_test/st_markdown-many_elements_in_one_block[light_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_markdown_test/st_markdown-many_elements_in_one_block[light_theme-firefox].png](e2e_playwright/__snapshots__/linux/st_markdown_test/st_markdown-many_elements_in_one_block[light_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/st_markdown_test/st_markdown-many_elements_in_one_block[light_theme-webkit].png](e2e_playwright/__snapshots__/linux/st_markdown_test/st_markdown-many_elements_in_one_block[light_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/st_markdown_test/st_markdown-unsafe_allow_html_with_help[webkit].png](e2e_playwright/__snapshots__/linux/st_markdown_test/st_markdown-unsafe_allow_html_with_help[webkit].png)
- [e2e_playwright/st_alert.py](e2e_playwright/st_alert.py)
- [e2e_playwright/st_alert_test.py](e2e_playwright/st_alert_test.py)
- [e2e_playwright/st_caption.py](e2e_playwright/st_caption.py)
- [e2e_playwright/st_caption_test.py](e2e_playwright/st_caption_test.py)
- [e2e_playwright/st_code.py](e2e_playwright/st_code.py)
- [e2e_playwright/st_code_test.py](e2e_playwright/st_code_test.py)
- [e2e_playwright/st_heading.py](e2e_playwright/st_heading.py)
- [e2e_playwright/st_heading_test.py](e2e_playwright/st_heading_test.py)
- [e2e_playwright/st_html.py](e2e_playwright/st_html.py)
- [e2e_playwright/st_html_test.py](e2e_playwright/st_html_test.py)
- [e2e_playwright/st_json.py](e2e_playwright/st_json.py)
- [e2e_playwright/st_json_test.py](e2e_playwright/st_json_test.py)
- [e2e_playwright/st_markdown.py](e2e_playwright/st_markdown.py)
- [e2e_playwright/st_markdown_test.py](e2e_playwright/st_markdown_test.py)
- [frontend/app/src/assets/fonts/MaterialSymbols/MaterialSymbols-Rounded.woff2](frontend/app/src/assets/fonts/MaterialSymbols/MaterialSymbols-Rounded.woff2)
- [frontend/lib/src/components/elements/AlertElement/AlertElement.test.tsx](frontend/lib/src/components/elements/AlertElement/AlertElement.test.tsx)
- [frontend/lib/src/components/elements/AlertElement/AlertElement.tsx](frontend/lib/src/components/elements/AlertElement/AlertElement.tsx)
- [frontend/lib/src/components/elements/AlertElement/styled-components.tsx](frontend/lib/src/components/elements/AlertElement/styled-components.tsx)
- [frontend/lib/src/components/elements/AlertElement/utils.test.ts](frontend/lib/src/components/elements/AlertElement/utils.test.ts)
- [frontend/lib/src/components/elements/AlertElement/utils.ts](frontend/lib/src/components/elements/AlertElement/utils.ts)
- [frontend/lib/src/components/elements/CodeBlock/StreamlitSyntaxHighlighter.test.tsx](frontend/lib/src/components/elements/CodeBlock/StreamlitSyntaxHighlighter.test.tsx)
- [frontend/lib/src/components/elements/CodeBlock/StreamlitSyntaxHighlighter.tsx](frontend/lib/src/components/elements/CodeBlock/StreamlitSyntaxHighlighter.tsx)
- [frontend/lib/src/components/elements/CodeBlock/styled-components.ts](frontend/lib/src/components/elements/CodeBlock/styled-components.ts)
- [frontend/lib/src/components/elements/Expander/animateHeight.test.ts](frontend/lib/src/components/elements/Expander/animateHeight.test.ts)
- [frontend/lib/src/components/elements/Expander/animateHeight.ts](frontend/lib/src/components/elements/Expander/animateHeight.ts)
- [frontend/lib/src/components/elements/Expander/useDetailsAnimation.test.ts](frontend/lib/src/components/elements/Expander/useDetailsAnimation.test.ts)
- [frontend/lib/src/components/elements/Expander/useDetailsAnimation.ts](frontend/lib/src/components/elements/Expander/useDetailsAnimation.ts)
- [frontend/lib/src/components/elements/Html/Html.test.tsx](frontend/lib/src/components/elements/Html/Html.test.tsx)
- [frontend/lib/src/components/elements/Html/Html.tsx](frontend/lib/src/components/elements/Html/Html.tsx)
- [frontend/lib/src/components/elements/Json/Json.tsx](frontend/lib/src/components/elements/Json/Json.tsx)
- [frontend/lib/src/components/elements/Json/useJsonTooltip.ts](frontend/lib/src/components/elements/Json/useJsonTooltip.ts)
- [frontend/lib/src/components/elements/Markdown/Markdown.test.tsx](frontend/lib/src/components/elements/Markdown/Markdown.test.tsx)
- [frontend/lib/src/components/elements/Markdown/Markdown.tsx](frontend/lib/src/components/elements/Markdown/Markdown.tsx)
- [frontend/lib/src/components/shared/AlertContainer/AlertContainer.test.tsx](frontend/lib/src/components/shared/AlertContainer/AlertContainer.test.tsx)
- [frontend/lib/src/components/shared/AlertContainer/AlertContainer.tsx](frontend/lib/src/components/shared/AlertContainer/AlertContainer.tsx)
- [frontend/lib/src/components/shared/AlertContainer/styled-components.ts](frontend/lib/src/components/shared/AlertContainer/styled-components.ts)
- [frontend/lib/src/components/shared/AlertContainer/types.ts](frontend/lib/src/components/shared/AlertContainer/types.ts)
- [frontend/lib/src/components/shared/ErrorElement/styled-components.ts](frontend/lib/src/components/shared/ErrorElement/styled-components.ts)
- [frontend/lib/src/components/shared/Icon/Icon.tsx](frontend/lib/src/components/shared/Icon/Icon.tsx)
- [frontend/lib/src/components/shared/StreamlitMarkdown/Heading.test.tsx](frontend/lib/src/components/shared/StreamlitMarkdown/Heading.test.tsx)
- [frontend/lib/src/components/shared/StreamlitMarkdown/Heading.tsx](frontend/lib/src/components/shared/StreamlitMarkdown/Heading.tsx)
- [frontend/lib/src/components/shared/StreamlitMarkdown/StreamlitMarkdown.test.tsx](frontend/lib/src/components/shared/StreamlitMarkdown/StreamlitMarkdown.test.tsx)
- [frontend/lib/src/components/shared/StreamlitMarkdown/StreamlitMarkdown.tsx](frontend/lib/src/components/shared/StreamlitMarkdown/StreamlitMarkdown.tsx)
- [frontend/lib/src/components/shared/StreamlitMarkdown/styled-components.ts](frontend/lib/src/components/shared/StreamlitMarkdown/styled-components.ts)
- [frontend/lib/src/components/widgets/DataFrame/columns/cells/JsonViewer.tsx](frontend/lib/src/components/widgets/DataFrame/columns/cells/JsonViewer.tsx)
- [frontend/lib/src/util/reactJsonViewCompat.ts](frontend/lib/src/util/reactJsonViewCompat.ts)
- [frontend/lib/src/util/resolveDefaultExport.test.ts](frontend/lib/src/util/resolveDefaultExport.test.ts)
- [frontend/vitest.setup.ts](frontend/vitest.setup.ts)
- [lib/streamlit/__init__.py](lib/streamlit/__init__.py)
- [lib/streamlit/cursor.py](lib/streamlit/cursor.py)
- [lib/streamlit/delta_generator.py](lib/streamlit/delta_generator.py)
- [lib/streamlit/elements/alert.py](lib/streamlit/elements/alert.py)
- [lib/streamlit/elements/code.py](lib/streamlit/elements/code.py)
- [lib/streamlit/elements/heading.py](lib/streamlit/elements/heading.py)
- [lib/streamlit/elements/html.py](lib/streamlit/elements/html.py)
- [lib/streamlit/elements/json.py](lib/streamlit/elements/json.py)
- [lib/streamlit/elements/markdown.py](lib/streamlit/elements/markdown.py)
- [lib/streamlit/elements/progress.py](lib/streamlit/elements/progress.py)
- [lib/streamlit/elements/spinner.py](lib/streamlit/elements/spinner.py)
- [lib/streamlit/elements/text.py](lib/streamlit/elements/text.py)
- [lib/streamlit/elements/write.py](lib/streamlit/elements/write.py)
- [lib/streamlit/logger.py](lib/streamlit/logger.py)
- [lib/streamlit/material_icon_names.py](lib/streamlit/material_icon_names.py)
- [lib/streamlit/string_util.py](lib/streamlit/string_util.py)
- [lib/streamlit/type_util.py](lib/streamlit/type_util.py)
- [lib/tests/streamlit/cursor_test.py](lib/tests/streamlit/cursor_test.py)
- [lib/tests/streamlit/delta_generator_test.py](lib/tests/streamlit/delta_generator_test.py)
- [lib/tests/streamlit/elements/alert_test.py](lib/tests/streamlit/elements/alert_test.py)
- [lib/tests/streamlit/elements/code_test.py](lib/tests/streamlit/elements/code_test.py)
- [lib/tests/streamlit/elements/heading_test.py](lib/tests/streamlit/elements/heading_test.py)
- [lib/tests/streamlit/elements/html_test.py](lib/tests/streamlit/elements/html_test.py)
- [lib/tests/streamlit/elements/markdown_test.py](lib/tests/streamlit/elements/markdown_test.py)
- [lib/tests/streamlit/elements/progress_test.py](lib/tests/streamlit/elements/progress_test.py)
- [lib/tests/streamlit/logger_test.py](lib/tests/streamlit/logger_test.py)
- [lib/tests/streamlit/spinner_test.py](lib/tests/streamlit/spinner_test.py)
- [lib/tests/streamlit/streamlit_test.py](lib/tests/streamlit/streamlit_test.py)
- [lib/tests/streamlit/string_util_test.py](lib/tests/streamlit/string_util_test.py)
- [lib/tests/streamlit/type_util_test.py](lib/tests/streamlit/type_util_test.py)
- [lib/tests/streamlit/write_test.py](lib/tests/streamlit/write_test.py)
- [proto/streamlit/proto/Code.proto](proto/streamlit/proto/Code.proto)
- [proto/streamlit/proto/Json.proto](proto/streamlit/proto/Json.proto)
- [proto/streamlit/proto/Progress.proto](proto/streamlit/proto/Progress.proto)

</details>



This document explains Streamlit's core element rendering system, with a focus on the polymorphic behavior of `st.write`. It covers how different data types are detected, dispatched to appropriate rendering methods, and ultimately transformed into UI elements through the element creation pipeline.

## Overview

The element system in Streamlit provides a unified interface for rendering diverse data types through the `st.write` function and specialized element methods. This system acts as a smart dispatcher that examines input data, determines the most appropriate visualization method, and delegates to specialized rendering functions.

The core components include:
- **WriteMixin**: Contains the main `write()` and `write_stream()` methods [lib/streamlit/elements/write.py:63]().
- **Type Detection System**: Utilities in `type_util.py` for identifying data types without expensive imports [lib/streamlit/type_util.py:15]().
- **Dataframe Utilities**: Logic in `dataframe_util.py` for identifying and handling tabular data [lib/streamlit/dataframe_util.py:1]().
- **DeltaGenerator Integration**: The rendering pipeline that creates UI elements by enqueuing messages to the frontend [lib/streamlit/delta_generator.py:48-110]().

Sources: [lib/streamlit/elements/write.py:1-63](), [lib/streamlit/type_util.py:1-120](), [lib/streamlit/delta_generator.py:48-110]()

## st.write Polymorphic Dispatch System

### Dispatch Flow: Natural Language to Code Entities

The following diagram bridges the conceptual "Natural Language Space" of user inputs to the specific "Code Entity Space" handlers within the `DeltaGenerator` and `WriteMixin`.

**st.write Dispatch Pipeline**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        input_str["'HelloWorld'"]
        input_df["pd.DataFrame(...)"]
        input_chart["alt.Chart(...)"]
        input_err["Exception(...)"]
        input_stream["Generator/Iterator"]
    end

    subgraph "Code Entity Space"
        write_call["WriteMixin.write()"]
        type_util_check["type_util.is_type()"]
        df_util_check["dataframe_util.is_dataframe_like()"]
        
        handler_md["MarkdownMixin._markdown()"]
        handler_df["ArrowMixin.dataframe()"]
        handler_chart["VegaChartsMixin.altair_chart()"]
        handler_exc["ExceptionMixin.exception()"]
        handler_stream["WriteMixin.write_stream()"]
    end

    input_str --> write_call
    input_df --> write_call
    input_chart --> write_call
    input_err --> write_call
    input_stream --> write_call

    write_call --> type_util_check
    write_call --> df_util_check

    type_util_check -->|is_type| handler_chart
    type_util_check -->|is_exception| handler_exc
    df_util_check -->|is_dataframe_like| handler_df
    
    write_call -->|is_string| handler_md
    write_call -->|is_generator| handler_stream
```
Sources: [lib/streamlit/elements/write.py:411-577](), [lib/streamlit/type_util.py:99-121](), [lib/streamlit/dataframe_util.py:100-150]()

### Type Detection Priority

The `write()` method processes inputs in a specific order, implementing a priority-based dispatch system. If multiple arguments are passed, it buffers strings and flushes them when a non-string type is encountered [lib/streamlit/elements/write.py:432-442]().

| Priority | Type Check / Condition | Handler Method | Code Reference |
|----------|-----------------------|----------------|----------------|
| 1 | Single string optimization | `dg.markdown()` | [lib/streamlit/elements/write.py:411-417]() |
| 2 | `isinstance(arg, Exception)` | `dg.exception()` | [lib/streamlit/elements/write.py:456-458]() |
| 3 | `is_type(arg, _ALTAIR_RE)` | `dg.altair_chart()` | [lib/streamlit/elements/write.py:465-467]() |
| 4 | `is_dataframe_like(arg)` | `dg.dataframe()` | [lib/streamlit/elements/write.py:462-464]() |
| 5 | `is_plotly_chart(arg)` | `dg.plotly_chart()` | [lib/streamlit/elements/write.py:471-473]() |
| 6 | `is_graphviz_chart(arg)` | `dg.graphviz_chart()` | [lib/streamlit/elements/write.py:477-479]() |
| 7 | `is_sympy_expression(arg)` | `dg.latex()` | [lib/streamlit/elements/write.py:483-485]() |
| 8 | `is_keras_model(arg)` | `dg.help()` | [lib/streamlit/elements/write.py:489-491]() |
| 9 | `inspect.isgenerator(arg)` | `self.write_stream()` | [lib/streamlit/elements/write.py:524-531]() |
| 10 | `dataclasses.is_dataclass(arg)` | `dg.json()` | [lib/streamlit/elements/write.py:503-505]() |

Sources: [lib/streamlit/elements/write.py:444-577](), [lib/streamlit/type_util.py:178-249]()

## Type Detection System

### Core Detection Utilities (`type_util.py`)

Streamlit uses a lazy type detection system to avoid importing heavy libraries like `pandas`, `numpy`, or `plotly` unless they are already present in the user's environment.

**Type Utility Architecture**
```mermaid
graph LR
    subgraph "Detection Logic"
        is_type["type_util.is_type()"]
        get_fqn["type_util.get_fqn_type()"]
        match["Regex Pattern Match"]
    end

    subgraph "Specific Checkers"
        altair["is_altair_chart()"]
        plotly["is_plotly_chart()"]
        pillow["is_pillow_image()"]
        openai["is_openai_chunk()"]
    end

    is_type --> get_fqn
    get_fqn --> match
    match --> altair
    match --> plotly
    match --> pillow
    match --> openai
```

- **`is_type(obj, fqn_type_pattern)`**: The primary entry point. It checks the object's fully qualified name (FQN) against a string or regex [lib/streamlit/type_util.py:99-121]().
- **`get_fqn_type(obj)`**: Returns a string representing the module and class name (e.g., `pandas.core.frame.DataFrame`) [lib/streamlit/type_util.py:144-146]().
- **`is_dataframe_like(obj)`**: Located in `dataframe_util.py`, this checks for common tabular traits or specific FQNs for Pandas, Polars, and Arrow [lib/streamlit/dataframe_util.py:100-150]().

Sources: [lib/streamlit/type_util.py:96-146](), [lib/streamlit/dataframe_util.py:100-150]()

## Stream Processing System (`write_stream`)

The `write_stream()` method handles generators, iterables, and streaming data (like LLM responses) by iterating through chunks and updating the UI dynamically.

### write_stream Pipeline

1. **Input Normalization**: Converts async generators to sync generators using internal adapters [lib/streamlit/elements/write.py:194-204]().
2. **Chunk Processing**:
    - **Strings**: Appended to a buffer and rendered with a typewriter effect using `dg.markdown()` [lib/streamlit/elements/write.py:230-245]().
    - **OpenAI/LangChain Chunks**: Detected via chunk validators. Content is extracted and treated as text [lib/streamlit/elements/write.py:210-221]().
    - **Other Types**: Flushes any existing text buffer and calls `st.write()` for the new object [lib/streamlit/elements/write.py:247-252]().

Sources: [lib/streamlit/elements/write.py:65-255](), [lib/streamlit/type_util.py:221-228]()

## Markdown, Heading, Alert, Code, JSON & HTML Elements

Beyond generic writing, Streamlit exposes dedicated mixins for atomic non-widget presentation elements.

### MarkdownMixin & Text Rendering
- **`MarkdownMixin`**: Implements `st.markdown()` and internal `_markdown()` helper supporting GitHub-flavored Markdown, LaTeX expressions via KaTeX, emoji shortcodes, and material symbols via `:material/icon_name:` [lib/streamlit/elements/markdown.py:39-90]().
- **Frontend Component**: Rendered by `StreamlitMarkdown` which delegates parsing to `react-markdown` alongside custom remark/rehype plugins [frontend/lib/src/components/shared/StreamlitMarkdown/StreamlitMarkdown.tsx:41-51]().

### Heading Elements
- **`HeadingMixin`**: Manages `st.header()`, `st.subheader()`, and `st.title()` elements, generating heading protobuf structures with anchor ID generation for table-of-contents or deep linking [lib/streamlit/elements/heading.py]()].

### Alert Elements
- **`AlertMixin`**: Powers `st.success()`, `st.warning()`, `st.info()`, and `st.error()`. Alerts support custom icons (including Material symbols), line-wrapping control, and title overrides [e2e_playwright/st_alert.py:17-140]().

### Code, JSON & HTML Elements
- **`CodeMixin`**: Powers `st.code()` with syntax highlighting via Prism/React syntax highlighters.
- **`JsonMixin`**: Powers `st.json()` for collapsible JSON trees.
- **`HtmlMixin`**: Powers `st.html()` for embedding raw HTML safely or through designated markup containers [lib/streamlit/elements/html.py]().

Sources: [lib/streamlit/elements/markdown.py:39-102](), [lib/streamlit/elements/heading.py](), [lib/streamlit/elements/alert.py](), [lib/streamlit/elements/code.py](), [lib/streamlit/elements/json.py](), [lib/streamlit/elements/html.py](), [frontend/lib/src/components/shared/StreamlitMarkdown/StreamlitMarkdown.tsx:41-51]()

---

# Page: Chart Components

# Chart Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/__snapshots__/linux/mpa_basics_test/collapsed-header-logo[webkit].png](e2e_playwright/__snapshots__/linux/mpa_basics_test/collapsed-header-logo[webkit].png)
- [e2e_playwright/__snapshots__/linux/mpa_basics_test/large-collapsed-header-logo[webkit].png](e2e_playwright/__snapshots__/linux/mpa_basics_test/large-collapsed-header-logo[webkit].png)
- [e2e_playwright/__snapshots__/linux/mpa_configure_sidebar_test/header-logo-no-sidebar[webkit].png](e2e_playwright/__snapshots__/linux/mpa_configure_sidebar_test/header-logo-no-sidebar[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_altair_chart_test/st_altair_chart-binding_widgets[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_altair_chart_test/st_altair_chart-binding_widgets[dark_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_altair_chart_test/st_altair_chart-binding_widgets[dark_theme-firefox].png](e2e_playwright/__snapshots__/linux/st_altair_chart_test/st_altair_chart-binding_widgets[dark_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/st_altair_chart_test/st_altair_chart-binding_widgets[dark_theme-webkit].png](e2e_playwright/__snapshots__/linux/st_altair_chart_test/st_altair_chart-binding_widgets[dark_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/st_altair_chart_test/st_altair_chart-binding_widgets[light_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_altair_chart_test/st_altair_chart-binding_widgets[light_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_altair_chart_test/st_altair_chart-binding_widgets[light_theme-firefox].png](e2e_playwright/__snapshots__/linux/st_altair_chart_test/st_altair_chart-binding_widgets[light_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/st_altair_chart_test/st_altair_chart-binding_widgets[light_theme-webkit].png](e2e_playwright/__snapshots__/linux/st_altair_chart_test/st_altair_chart-binding_widgets[light_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/st_graphviz_chart_test/st_graphviz_chart_engine-circo[chromium].png](e2e_playwright/__snapshots__/linux/st_graphviz_chart_test/st_graphviz_chart_engine-circo[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_graphviz_chart_test/st_graphviz_chart_engine-circo[firefox].png](e2e_playwright/__snapshots__/linux/st_graphviz_chart_test/st_graphviz_chart_engine-circo[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_graphviz_chart_test/st_graphviz_chart_engine-circo[webkit].png](e2e_playwright/__snapshots__/linux/st_graphviz_chart_test/st_graphviz_chart_engine-circo[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_graphviz_chart_test/st_graphviz_chart_engine-dot[chromium].png](e2e_playwright/__snapshots__/linux/st_graphviz_chart_test/st_graphviz_chart_engine-dot[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_graphviz_chart_test/st_graphviz_chart_engine-dot[firefox].png](e2e_playwright/__snapshots__/linux/st_graphviz_chart_test/st_graphviz_chart_engine-dot[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_graphviz_chart_test/st_graphviz_chart_engine-dot[webkit].png](e2e_playwright/__snapshots__/linux/st_graphviz_chart_test/st_graphviz_chart_engine-dot[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_logo_test/logo-large_w_sidebar_expanded[light_theme-webkit].png](e2e_playwright/__snapshots__/linux/st_logo_test/logo-large_w_sidebar_expanded[light_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/st_logo_test/logo-medium_w_sidebar_expanded[light_theme-webkit].png](e2e_playwright/__snapshots__/linux/st_logo_test/logo-medium_w_sidebar_expanded[light_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/st_logo_test/logo-navbar[light_theme-webkit].png](e2e_playwright/__snapshots__/linux/st_logo_test/logo-navbar[light_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/st_logo_test/logo-small_w_sidebar_expanded[light_theme-webkit].png](e2e_playwright/__snapshots__/linux/st_logo_test/logo-small_w_sidebar_expanded[light_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/st_plotly_chart_select_test/st_plotly_chart-unmounted_still_has_selection[chromium].png](e2e_playwright/__snapshots__/linux/st_plotly_chart_select_test/st_plotly_chart-unmounted_still_has_selection[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_plotly_chart_select_test/st_plotly_chart-unmounted_still_has_selection[firefox].png](e2e_playwright/__snapshots__/linux/st_plotly_chart_select_test/st_plotly_chart-unmounted_still_has_selection[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_plotly_chart_select_test/st_plotly_chart-unmounted_still_has_selection[webkit].png](e2e_playwright/__snapshots__/linux/st_plotly_chart_select_test/st_plotly_chart-unmounted_still_has_selection[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_plotly_chart_test/st_plotly_chart-toolbar_customization[chromium].png](e2e_playwright/__snapshots__/linux/st_plotly_chart_test/st_plotly_chart-toolbar_customization[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_plotly_chart_test/st_plotly_chart-toolbar_customization[firefox].png](e2e_playwright/__snapshots__/linux/st_plotly_chart_test/st_plotly_chart-toolbar_customization[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_plotly_chart_test/st_plotly_chart-toolbar_customization[webkit].png](e2e_playwright/__snapshots__/linux/st_plotly_chart_test/st_plotly_chart-toolbar_customization[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_pydeck_chart_test/st_pydeck_chart-globe_view[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_pydeck_chart_test/st_pydeck_chart-globe_view[dark_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_pydeck_chart_test/st_pydeck_chart-globe_view[light_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_pydeck_chart_test/st_pydeck_chart-globe_view[light_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_pydeck_chart_test/st_pydeck_chart-orbit_point_cloud[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_pydeck_chart_test/st_pydeck_chart-orbit_point_cloud[dark_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_pydeck_chart_test/st_pydeck_chart-orbit_point_cloud[light_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_pydeck_chart_test/st_pydeck_chart-orbit_point_cloud[light_theme-chromium].png)
- [e2e_playwright/st_altair_chart.py](e2e_playwright/st_altair_chart.py)
- [e2e_playwright/st_altair_chart_basic_select.py](e2e_playwright/st_altair_chart_basic_select.py)
- [e2e_playwright/st_altair_chart_basic_select_test.py](e2e_playwright/st_altair_chart_basic_select_test.py)
- [e2e_playwright/st_altair_chart_test.py](e2e_playwright/st_altair_chart_test.py)
- [e2e_playwright/st_area_chart.py](e2e_playwright/st_area_chart.py)
- [e2e_playwright/st_area_chart_test.py](e2e_playwright/st_area_chart_test.py)
- [e2e_playwright/st_bar_chart.py](e2e_playwright/st_bar_chart.py)
- [e2e_playwright/st_bar_chart_test.py](e2e_playwright/st_bar_chart_test.py)
- [e2e_playwright/st_graphviz_chart.py](e2e_playwright/st_graphviz_chart.py)
- [e2e_playwright/st_graphviz_chart_test.py](e2e_playwright/st_graphviz_chart_test.py)
- [e2e_playwright/st_line_chart.py](e2e_playwright/st_line_chart.py)
- [e2e_playwright/st_line_chart_test.py](e2e_playwright/st_line_chart_test.py)
- [e2e_playwright/st_map.py](e2e_playwright/st_map.py)
- [e2e_playwright/st_map_test.py](e2e_playwright/st_map_test.py)
- [e2e_playwright/st_metric.py](e2e_playwright/st_metric.py)
- [e2e_playwright/st_metric_test.py](e2e_playwright/st_metric_test.py)
- [e2e_playwright/st_plotly_chart.py](e2e_playwright/st_plotly_chart.py)
- [e2e_playwright/st_plotly_chart_select.py](e2e_playwright/st_plotly_chart_select.py)
- [e2e_playwright/st_plotly_chart_select_test.py](e2e_playwright/st_plotly_chart_select_test.py)
- [e2e_playwright/st_plotly_chart_test.py](e2e_playwright/st_plotly_chart_test.py)
- [e2e_playwright/st_pydeck_chart.py](e2e_playwright/st_pydeck_chart.py)
- [e2e_playwright/st_pydeck_chart_test.py](e2e_playwright/st_pydeck_chart_test.py)
- [e2e_playwright/st_scatter_chart.py](e2e_playwright/st_scatter_chart.py)
- [e2e_playwright/st_scatter_chart_test.py](e2e_playwright/st_scatter_chart_test.py)
- [e2e_playwright/st_vega_lite_chart.py](e2e_playwright/st_vega_lite_chart.py)
- [e2e_playwright/st_vega_lite_chart_test.py](e2e_playwright/st_vega_lite_chart_test.py)
- [frontend/component-v2-lib/src/theme.ts](frontend/component-v2-lib/src/theme.ts)
- [frontend/lib/src/components/elements/ArrowVegaLiteChart/ArrowVegaLiteChart.test.tsx](frontend/lib/src/components/elements/ArrowVegaLiteChart/ArrowVegaLiteChart.test.tsx)
- [frontend/lib/src/components/elements/ArrowVegaLiteChart/ArrowVegaLiteChart.tsx](frontend/lib/src/components/elements/ArrowVegaLiteChart/ArrowVegaLiteChart.tsx)
- [frontend/lib/src/components/elements/ArrowVegaLiteChart/CustomTheme.tsx](frontend/lib/src/components/elements/ArrowVegaLiteChart/CustomTheme.tsx)
- [frontend/lib/src/components/elements/ArrowVegaLiteChart/arrowUtils.ts](frontend/lib/src/components/elements/ArrowVegaLiteChart/arrowUtils.ts)
- [frontend/lib/src/components/elements/ArrowVegaLiteChart/styled-components.test.ts](frontend/lib/src/components/elements/ArrowVegaLiteChart/styled-components.test.ts)
- [frontend/lib/src/components/elements/ArrowVegaLiteChart/styled-components.ts](frontend/lib/src/components/elements/ArrowVegaLiteChart/styled-components.ts)
- [frontend/lib/src/components/elements/ArrowVegaLiteChart/useVegaElementPreprocessor.test.ts](frontend/lib/src/components/elements/ArrowVegaLiteChart/useVegaElementPreprocessor.test.ts)
- [frontend/lib/src/components/elements/ArrowVegaLiteChart/useVegaElementPreprocessor.ts](frontend/lib/src/components/elements/ArrowVegaLiteChart/useVegaElementPreprocessor.ts)
- [frontend/lib/src/components/elements/ArrowVegaLiteChart/useVegaEmbed.test.ts](frontend/lib/src/components/elements/ArrowVegaLiteChart/useVegaEmbed.test.ts)
- [frontend/lib/src/components/elements/ArrowVegaLiteChart/useVegaEmbed.ts](frontend/lib/src/components/elements/ArrowVegaLiteChart/useVegaEmbed.ts)
- [frontend/lib/src/components/elements/DeckGlJsonChart/DeckGlJsonChart.test.tsx](frontend/lib/src/components/elements/DeckGlJsonChart/DeckGlJsonChart.test.tsx)
- [frontend/lib/src/components/elements/DeckGlJsonChart/DeckGlJsonChart.tsx](frontend/lib/src/components/elements/DeckGlJsonChart/DeckGlJsonChart.tsx)
- [frontend/lib/src/components/elements/DeckGlJsonChart/types.ts](frontend/lib/src/components/elements/DeckGlJsonChart/types.ts)
- [frontend/lib/src/components/elements/DeckGlJsonChart/useDeckGl.test.tsx](frontend/lib/src/components/elements/DeckGlJsonChart/useDeckGl.test.tsx)
- [frontend/lib/src/components/elements/DeckGlJsonChart/useDeckGl.tsx](frontend/lib/src/components/elements/DeckGlJsonChart/useDeckGl.tsx)
- [frontend/lib/src/components/elements/DeckGlJsonChart/utils/jsonConverter.test.ts](frontend/lib/src/components/elements/DeckGlJsonChart/utils/jsonConverter.test.ts)
- [frontend/lib/src/components/elements/DeckGlJsonChart/utils/jsonConverter.ts](frontend/lib/src/components/elements/DeckGlJsonChart/utils/jsonConverter.ts)
- [frontend/lib/src/components/elements/GraphVizChart/GraphVizChart.test.tsx](frontend/lib/src/components/elements/GraphVizChart/GraphVizChart.test.tsx)
- [frontend/lib/src/components/elements/GraphVizChart/GraphVizChart.tsx](frontend/lib/src/components/elements/GraphVizChart/GraphVizChart.tsx)
- [frontend/lib/src/components/elements/GraphVizChart/styled-components.ts](frontend/lib/src/components/elements/GraphVizChart/styled-components.ts)
- [frontend/lib/src/components/elements/Metric/Metric.test.tsx](frontend/lib/src/components/elements/Metric/Metric.test.tsx)
- [frontend/lib/src/components/elements/Metric/Metric.tsx](frontend/lib/src/components/elements/Metric/Metric.tsx)
- [frontend/lib/src/components/elements/Metric/styled-components.ts](frontend/lib/src/components/elements/Metric/styled-components.ts)
- [frontend/lib/src/components/elements/PlotlyChart/CustomTheme.test.tsx](frontend/lib/src/components/elements/PlotlyChart/CustomTheme.test.tsx)
- [frontend/lib/src/components/elements/PlotlyChart/CustomTheme.tsx](frontend/lib/src/components/elements/PlotlyChart/CustomTheme.tsx)
- [frontend/lib/src/components/elements/PlotlyChart/PlotlyChart.test.tsx](frontend/lib/src/components/elements/PlotlyChart/PlotlyChart.test.tsx)
- [frontend/lib/src/components/elements/PlotlyChart/PlotlyChart.tsx](frontend/lib/src/components/elements/PlotlyChart/PlotlyChart.tsx)
- [frontend/lib/src/components/elements/PlotlyChart/utils.ts](frontend/lib/src/components/elements/PlotlyChart/utils.ts)
- [frontend/lib/src/components/widgets/BidiComponent/utils/theme.test.ts](frontend/lib/src/components/widgets/BidiComponent/utils/theme.test.ts)
- [frontend/lib/src/components/widgets/BidiComponent/utils/theme.ts](frontend/lib/src/components/widgets/BidiComponent/utils/theme.ts)
- [frontend/lib/src/theme/getColors.ts](frontend/lib/src/theme/getColors.ts)
- [frontend/lib/src/theme/types.ts](frontend/lib/src/theme/types.ts)
- [lib/streamlit/components/v1/component_arrow.py](lib/streamlit/components/v1/component_arrow.py)
- [lib/streamlit/dataframe_util.py](lib/streamlit/dataframe_util.py)
- [lib/streamlit/elements/arrow.py](lib/streamlit/elements/arrow.py)
- [lib/streamlit/elements/deck_gl_json_chart.py](lib/streamlit/elements/deck_gl_json_chart.py)
- [lib/streamlit/elements/graphviz_chart.py](lib/streamlit/elements/graphviz_chart.py)
- [lib/streamlit/elements/lib/built_in_chart_utils.py](lib/streamlit/elements/lib/built_in_chart_utils.py)
- [lib/streamlit/elements/lib/pandas_styler_utils.py](lib/streamlit/elements/lib/pandas_styler_utils.py)
- [lib/streamlit/elements/map.py](lib/streamlit/elements/map.py)
- [lib/streamlit/elements/metric.py](lib/streamlit/elements/metric.py)
- [lib/streamlit/elements/plotly_chart.py](lib/streamlit/elements/plotly_chart.py)
- [lib/streamlit/elements/vega_charts.py](lib/streamlit/elements/vega_charts.py)
- [lib/streamlit/elements/widgets/data_editor.py](lib/streamlit/elements/widgets/data_editor.py)
- [lib/tests/streamlit/dataframe_util_test.py](lib/tests/streamlit/dataframe_util_test.py)
- [lib/tests/streamlit/elements/arrow_dataframe_test.py](lib/tests/streamlit/elements/arrow_dataframe_test.py)
- [lib/tests/streamlit/elements/data_editor_test.py](lib/tests/streamlit/elements/data_editor_test.py)
- [lib/tests/streamlit/elements/graphviz_test.py](lib/tests/streamlit/elements/graphviz_test.py)
- [lib/tests/streamlit/elements/map_test.py](lib/tests/streamlit/elements/map_test.py)
- [lib/tests/streamlit/elements/metric_test.py](lib/tests/streamlit/elements/metric_test.py)
- [lib/tests/streamlit/elements/plotly_chart_test.py](lib/tests/streamlit/elements/plotly_chart_test.py)
- [lib/tests/streamlit/elements/pydeck_test.py](lib/tests/streamlit/elements/pydeck_test.py)
- [lib/tests/streamlit/elements/vega_charts_test.py](lib/tests/streamlit/elements/vega_charts_test.py)
- [lib/tests/streamlit/typing/audio_input_types.py](lib/tests/streamlit/typing/audio_input_types.py)
- [lib/tests/streamlit/typing/chat_input_types.py](lib/tests/streamlit/typing/chat_input_types.py)
- [lib/tests/streamlit/typing/file_uploader_types.py](lib/tests/streamlit/typing/file_uploader_types.py)
- [lib/tests/streamlit/typing/graphviz_chart_types.py](lib/tests/streamlit/typing/graphviz_chart_types.py)
- [lib/tests/streamlit/typing/plotly_chart_types.py](lib/tests/streamlit/typing/plotly_chart_types.py)
- [lib/tests/streamlit/typing/vega_charts_types.py](lib/tests/streamlit/typing/vega_charts_types.py)
- [proto/streamlit/proto/DeckGlJsonChart.proto](proto/streamlit/proto/DeckGlJsonChart.proto)
- [proto/streamlit/proto/GraphVizChart.proto](proto/streamlit/proto/GraphVizChart.proto)
- [proto/streamlit/proto/Metric.proto](proto/streamlit/proto/Metric.proto)
- [proto/streamlit/proto/PlotlyChart.proto](proto/streamlit/proto/PlotlyChart.proto)

</details>



This page details Streamlit's chart component implementations, including Vega-Lite/Altair charts (`st.altair_chart`, `st.line_chart`, `st.bar_chart`, etc.), Plotly charts (`st.plotly_chart`), PyDeck maps (`st.pydeck_chart`, `st.map`), metric elements (`st.metric`), Matplotlib charts (`st.pyplot`), and GraphViz charts (`st.graphviz_chart`). These components handle data conversion, chart specification generation, and interactive widget state synchronization.

## Overview

Streamlit supports multiple charting libraries through dedicated mixin classes that handle data conversion, specification preparation, and protobuf marshalling.

### Chart Implementation Mapping

| Chart Type | Command(s) | Mixin Class | Protocol Buffer | Source File |
| :--- | :--- | :--- | :--- | :--- |
| **Vega-Lite** | `st.altair_chart`, `st.line_chart`, `st.bar_chart`, `st.area_chart`, `st.scatter_chart` | `VegaChartsMixin` | `VegaLiteChart` | [lib/streamlit/elements/vega_charts.py:1]() |
| **Plotly** | `st.plotly_chart` | `PlotlyMixin` | `PlotlyChart` | [lib/streamlit/elements/plotly_chart.py:1]() |
| **PyDeck** | `st.pydeck_chart`, `st.map` | `PydeckMixin`, `MapMixin` | `DeckGlJsonChart` | [lib/streamlit/elements/deck_gl_json_chart.py:1](), [lib/streamlit/elements/map.py:88]() |
| **Metric** | `st.metric` | `MetricMixin` | `Metric` | [lib/streamlit/elements/metric.py:102]() |
| **Matplotlib** | `st.pyplot` | `PyplotMixin` | `ImageList` | [lib/streamlit/elements/pyplot.py:37]() |
| **GraphViz** | `st.graphviz_chart` | `GraphvizMixin` | `GraphVizChart` | [lib/streamlit/elements/graphviz_chart.py:50]() |

Sources: [lib/streamlit/elements/vega_charts.py:1](), [lib/streamlit/elements/plotly_chart.py:1](), [lib/streamlit/elements/deck_gl_json_chart.py:1](), [lib/streamlit/elements/map.py:88-103](), [lib/streamlit/elements/metric.py:102-122](), [lib/streamlit/elements/graphviz_chart.py:50-51]()

---

## Vega-Lite Chart System

The Vega-Lite chart system is implemented via `VegaChartsMixin`. It supports both native Altair objects and Streamlit's high-level "built-in" chart commands.

### Altair Chart Processing Pipeline

Streamlit intercepts Altair's serialization to optimize data transfer by converting DataFrames into Apache Arrow format via custom data transformers.

**Diagram: Altair to Vega-Lite Data Flow**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserChart["UserAltairChart"]
        UserData["InputDataFrame"]
    end

    subgraph "CodeEntitySpace"
        VegaMixin["VegaChartsMixin.altair_chart"]
        ConvertSpec["_convert_altair_to_vega_lite_spec"]
        EnableTransformer["alt.data_transformers.enable"]
        ToArrowDataset["_to_arrow_dataset"]
        ConvertArrow["dataframe_util.convert_anything_to_arrow_bytes"]
    end

    subgraph "ProtobufMarshalling"
        Proto["VegaLiteLiteChartProto"]
        Datasets["datasets"]
    end

    UserChart --> VegaMixin
    UserData --> VegaMixin
    VegaMixin --> ConvertSpec
    ConvertSpec --> EnableTransformer
    EnableTransformer --> ToArrowDataset
    ToArrowDataset --> ConvertArrow
    ToArrowDataset --> Datasets
    Datasets --> Proto
```

**Key Functions & Classes:**
- `VegaLiteState`: Read-only dictionary-like object storing Vega-Lite event states (e.g., selections) [lib/streamlit/elements/vega_charts.py:104-126]().
- `VegaLiteStateSerde`: Deserializes JSON payloads received from the frontend into `VegaLiteState` instances [lib/tests/streamlit/elements/vega_charts_test.py:39-46]().
- `_convert_altair_to_vega_lite_spec`: Enables a custom data transformer before calling Altair's `to_dict()` [lib/streamlit/elements/vega_charts.py:1229-1263]().
- `_to_arrow_dataset`: Intercepts data during serialization, converts it to Arrow bytes, and stores it in the dataset payload registry [lib/streamlit/elements/vega_charts.py:1200-1226]().

Sources: [lib/streamlit/elements/vega_charts.py:104-126](), [lib/streamlit/elements/vega_charts.py:1200-1263](), [lib/tests/streamlit/elements/vega_charts_test.py:39-46]()

### Built-in Chart Commands (`st.line_chart`, etc.)

Commands like `st.line_chart`, `st.bar_chart`, `st.area_chart`, and `st.scatter_chart` are convenience wrappers that generate an Altair chart specification from raw data using `generate_chart`.

- **`generate_chart`**: Located in `built_in_chart_utils.py`, it inspects input data, performs melting/reshaping for wide-to-long structures, maps encodings, and constructs the Vega-Lite specification [lib/streamlit/elements/lib/built_in_chart_utils.py:134-172]().

Sources: [lib/streamlit/elements/lib/built_in_chart_utils.py:134-172]()

---

## Plotly Chart System

`st.plotly_chart` allows interactive Plotly figures with automatic theme configuration via `configure_streamlit_plotly_theme` [lib/streamlit/elements/plotly_chart.py:75]().

### Data Marshalling and Interactivity

Plotly charts can function as widgets when `on_select` is enabled, transmitting point, box, and lasso selections back to the backend.

**Diagram: Plotly Event Handling**

```mermaid
graph TD
    subgraph "FrontendSpace"
        PlotlyComp["PlotlyComponent.tsx"]
        HandleSel["handleSelection"]
    end

    subgraph "BackendSpace"
        PlotlyMixin["PlotlyMixin.plotly_chart"]
        Serde["PlotlyChartSelectionSerde"]
        State["PlotlySelectionState"]
    end

    PlotlyComp -- "onSelected" --> HandleSel
    HandleSel -- "BackMsg" --> WidgetStateManager["WidgetStateManager"]
    WidgetStateManager -- "JSON Payload" --> Serde
    Serde -- "Deserializes" --> State
```

**Implementation Details:**
- **Theme Injection**: Streamlit configures a unified Plotly template matching the active theme [lib/streamlit/elements/plotly_chart.py:74-76]().
- **Serialization**: Figures are serialized via `fig.to_json()` and passed to the `PlotlyChart` protocol buffer [lib/streamlit/elements/plotly_chart.py:1]().
- **Selection State**: `PlotlySelectionState` exposes `points`, `point_indices`, `box`, and `lasso` selections [lib/streamlit/elements/plotly_chart.py:98-184]().

Sources: [lib/streamlit/elements/plotly_chart.py:74-76](), [lib/streamlit/elements/plotly_chart.py:98-184]()

---

## PyDeck and Map Components

`st.pydeck_chart` and `st.map` render deck.gl spatial visualizations.

### PyDeck Interactivity and `st.map`
- **PyDeck Selection**: Supports `single-object` and `multi-object` selection modes via `parse_selection_mode` [lib/streamlit/elements/deck_gl_json_chart.py:84-121](). Layer IDs must be explicitly defined to maintain state across reruns [lib/streamlit/elements/deck_gl_json_chart.py:124-145]().
- **`st.map` Wrapper**: Automatically detects latitude and longitude columns (`lat`, `latitude`, `lon`, `longitude`), calculates optimal zoom/viewport levels, and constructs a `ScatterplotLayer` [lib/streamlit/elements/map.py:58-85]().

Sources: [lib/streamlit/elements/deck_gl_json_chart.py:84-145](), [lib/streamlit/elements/map.py:58-85]()

---

## Metric Element

`st.metric` renders metrics with large fonts, optional change indicators, deltas, and embedded micro-charts.

- **`MetricMixin`**: Implements the `.metric()` method, parsing labels, values, deltas, and icon/emoji configurations [lib/streamlit/elements/metric.py:102-122]().
- **Color & Arrow Mappings**: Translates `delta_color` and `delta_arrow` strings into corresponding `MetricProto` enum values [lib/streamlit/elements/metric.py:68-93]().

Sources: [lib/streamlit/elements/metric.py:68-122]()

---

## Data Conversion and Chart Interactivity

Streamlit handles diverse data inputs (Pandas, NumPy, Arrow, Polars, lists, dicts) through robust conversion utilities in `dataframe_util.py` and `type_util.py`.

### Data Formats & Arrow Conversion
- **`dataframe_util`**: Provides functions like `convert_anything_to_pandas_df` and `convert_pandas_df_to_arrow_bytes` to normalize data into formats consumable by charting components [lib/streamlit/dataframe_util.py:1]().
- **Type Detection**: `type_util` verifies object types using fully-qualified name matching without requiring top-level imports [lib/streamlit/type_util.py:1]().

Sources: [lib/streamlit/dataframe_util.py:1](), [lib/streamlit/type_util.py:1]()

---

## Matplotlib and GraphViz

### st.pyplot
- **Marshalling**: Captures active Matplotlib figures into a `BytesIO` buffer as PNG image data and transmits them via image list protocol buffers [lib/streamlit/elements/pyplot.py:1]().
- **Thread Safety**: Encourages explicit `Figure` passing to prevent cross-session race conditions.

### st.graphviz_chart
- **Serialization**: Extracts DOT language strings from GraphViz graph objects via the `.source` attribute and marshals them into `GraphVizChart` protos [lib/streamlit/elements/graphviz_chart.py:1]().

Sources: [lib/streamlit/elements/pyplot.py:1](), [lib/streamlit/elements/graphviz_chart.py:1]()

---

# Page: Layout System

# Layout System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/__snapshots__/linux/appnode_hierarchy_test/appnode_hierarchy-long_compute[chromium].png](e2e_playwright/__snapshots__/linux/appnode_hierarchy_test/appnode_hierarchy-long_compute[chromium].png)
- [e2e_playwright/__snapshots__/linux/appnode_hierarchy_test/appnode_hierarchy-long_compute[firefox].png](e2e_playwright/__snapshots__/linux/appnode_hierarchy_test/appnode_hierarchy-long_compute[firefox].png)
- [e2e_playwright/__snapshots__/linux/appnode_hierarchy_test/appnode_hierarchy-long_compute[webkit].png](e2e_playwright/__snapshots__/linux/appnode_hierarchy_test/appnode_hierarchy-long_compute[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_altair_chart_test/st_altair_chart-show_chart_data[chromium].png](e2e_playwright/__snapshots__/linux/st_altair_chart_test/st_altair_chart-show_chart_data[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_altair_chart_test/st_altair_chart-show_chart_data[firefox].png](e2e_playwright/__snapshots__/linux/st_altair_chart_test/st_altair_chart-show_chart_data[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_altair_chart_test/st_altair_chart-show_chart_data[webkit].png](e2e_playwright/__snapshots__/linux/st_altair_chart_test/st_altair_chart-show_chart_data[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_columns_test/st_columns-vertical_alignment_bottom[chromium].png](e2e_playwright/__snapshots__/linux/st_columns_test/st_columns-vertical_alignment_bottom[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_columns_test/st_columns-vertical_alignment_bottom[firefox].png](e2e_playwright/__snapshots__/linux/st_columns_test/st_columns-vertical_alignment_bottom[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_columns_test/st_columns-vertical_alignment_bottom[webkit].png](e2e_playwright/__snapshots__/linux/st_columns_test/st_columns-vertical_alignment_bottom[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_columns_test/st_columns-vertical_alignment_center[chromium].png](e2e_playwright/__snapshots__/linux/st_columns_test/st_columns-vertical_alignment_center[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_columns_test/st_columns-vertical_alignment_center[firefox].png](e2e_playwright/__snapshots__/linux/st_columns_test/st_columns-vertical_alignment_center[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_columns_test/st_columns-vertical_alignment_top[chromium].png](e2e_playwright/__snapshots__/linux/st_columns_test/st_columns-vertical_alignment_top[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_columns_test/st_columns-vertical_alignment_top[firefox].png](e2e_playwright/__snapshots__/linux/st_columns_test/st_columns-vertical_alignment_top[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_columns_test/st_columns-vertical_alignment_top[webkit].png](e2e_playwright/__snapshots__/linux/st_columns_test/st_columns-vertical_alignment_top[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_selections_test/st_dataframe-multi_row_column_and_cell_select[chromium].png](e2e_playwright/__snapshots__/linux/st_dataframe_selections_test/st_dataframe-multi_row_column_and_cell_select[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_selections_test/st_dataframe-multi_row_column_and_cell_select[firefox].png](e2e_playwright/__snapshots__/linux/st_dataframe_selections_test/st_dataframe-multi_row_column_and_cell_select[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_layouts_container_alignment_test/st_layouts_container_alignment-container-horizontal-centered-elements[chromium].png](e2e_playwright/__snapshots__/linux/st_layouts_container_alignment_test/st_layouts_container_alignment-container-horizontal-centered-elements[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_layouts_container_alignment_test/st_layouts_container_alignment-container-horizontal-centered-elements[firefox].png](e2e_playwright/__snapshots__/linux/st_layouts_container_alignment_test/st_layouts_container_alignment-container-horizontal-centered-elements[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_layouts_container_alignment_test/st_layouts_container_alignment-container-horizontal-centered-elements[webkit].png](e2e_playwright/__snapshots__/linux/st_layouts_container_alignment_test/st_layouts_container_alignment-container-horizontal-centered-elements[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_line_chart_test/st_line_chart-content_width_show_data[chromium].png](e2e_playwright/__snapshots__/linux/st_line_chart_test/st_line_chart-content_width_show_data[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_line_chart_test/st_line_chart-content_width_show_data[firefox].png](e2e_playwright/__snapshots__/linux/st_line_chart_test/st_line_chart-content_width_show_data[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_line_chart_test/st_line_chart-content_width_show_data[webkit].png](e2e_playwright/__snapshots__/linux/st_line_chart_test/st_line_chart-content_width_show_data[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_popover_test/st_popover-columns[chromium].png](e2e_playwright/__snapshots__/linux/st_popover_test/st_popover-columns[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_popover_test/st_popover-container[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_popover_test/st_popover-container[dark_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_popover_test/st_popover-container[dark_theme-firefox].png](e2e_playwright/__snapshots__/linux/st_popover_test/st_popover-container[dark_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/st_popover_test/st_popover-container[dark_theme-webkit].png](e2e_playwright/__snapshots__/linux/st_popover_test/st_popover-container[dark_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/st_popover_test/st_popover-container[light_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_popover_test/st_popover-container[light_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_popover_test/st_popover-container[light_theme-firefox].png](e2e_playwright/__snapshots__/linux/st_popover_test/st_popover-container[light_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/st_popover_test/st_popover-container[light_theme-webkit].png](e2e_playwright/__snapshots__/linux/st_popover_test/st_popover-container[light_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/st_popover_test/st_popover-width_500px[chromium].png](e2e_playwright/__snapshots__/linux/st_popover_test/st_popover-width_500px[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_popover_test/st_popover-width_content[chromium].png](e2e_playwright/__snapshots__/linux/st_popover_test/st_popover-width_content[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_toast_test/toast-above-dialog[chromium].png](e2e_playwright/__snapshots__/linux/st_toast_test/toast-above-dialog[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_toast_test/toast-above-dialog[firefox].png](e2e_playwright/__snapshots__/linux/st_toast_test/toast-above-dialog[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_toast_test/toast-above-dialog[webkit].png](e2e_playwright/__snapshots__/linux/st_toast_test/toast-above-dialog[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_toast_test/toast-custom-theme[firefox].png](e2e_playwright/__snapshots__/linux/st_toast_test/toast-custom-theme[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_toast_test/toast-default[dark_theme-firefox].png](e2e_playwright/__snapshots__/linux/st_toast_test/toast-default[dark_theme-firefox].png)
- [e2e_playwright/appnode_hierarchy.py](e2e_playwright/appnode_hierarchy.py)
- [e2e_playwright/appnode_hierarchy_test.py](e2e_playwright/appnode_hierarchy_test.py)
- [e2e_playwright/st_columns.py](e2e_playwright/st_columns.py)
- [e2e_playwright/st_columns_test.py](e2e_playwright/st_columns_test.py)
- [e2e_playwright/st_expander.py](e2e_playwright/st_expander.py)
- [e2e_playwright/st_expander_test.py](e2e_playwright/st_expander_test.py)
- [e2e_playwright/st_layouts_container_alignment.py](e2e_playwright/st_layouts_container_alignment.py)
- [e2e_playwright/st_menu_button.py](e2e_playwright/st_menu_button.py)
- [e2e_playwright/st_menu_button_test.py](e2e_playwright/st_menu_button_test.py)
- [e2e_playwright/st_popover.py](e2e_playwright/st_popover.py)
- [e2e_playwright/st_popover_test.py](e2e_playwright/st_popover_test.py)
- [e2e_playwright/st_tabs.py](e2e_playwright/st_tabs.py)
- [e2e_playwright/st_tabs_test.py](e2e_playwright/st_tabs_test.py)
- [e2e_playwright/st_toast.py](e2e_playwright/st_toast.py)
- [e2e_playwright/st_toast_test.py](e2e_playwright/st_toast_test.py)
- [frontend/connection/src/StaticConnection.test.tsx](frontend/connection/src/StaticConnection.test.tsx)
- [frontend/lib/src/components/core/Block/Block.test.tsx](frontend/lib/src/components/core/Block/Block.test.tsx)
- [frontend/lib/src/components/core/Block/Block.tsx](frontend/lib/src/components/core/Block/Block.tsx)
- [frontend/lib/src/components/core/Block/RenderNodeVisitor.test.tsx](frontend/lib/src/components/core/Block/RenderNodeVisitor.test.tsx)
- [frontend/lib/src/components/core/Block/RenderNodeVisitor.tsx](frontend/lib/src/components/core/Block/RenderNodeVisitor.tsx)
- [frontend/lib/src/components/core/Block/StyledElementContainerLayoutWrapper.tsx](frontend/lib/src/components/core/Block/StyledElementContainerLayoutWrapper.tsx)
- [frontend/lib/src/components/core/Block/styled-components.ts](frontend/lib/src/components/core/Block/styled-components.ts)
- [frontend/lib/src/components/core/Block/utils.test.ts](frontend/lib/src/components/core/Block/utils.test.ts)
- [frontend/lib/src/components/core/Block/utils.ts](frontend/lib/src/components/core/Block/utils.ts)
- [frontend/lib/src/components/core/Layout/useLayoutStyles.test.tsx](frontend/lib/src/components/core/Layout/useLayoutStyles.test.tsx)
- [frontend/lib/src/components/core/Layout/useLayoutStyles.ts](frontend/lib/src/components/core/Layout/useLayoutStyles.ts)
- [frontend/lib/src/components/elements/Expander/Expander.test.tsx](frontend/lib/src/components/elements/Expander/Expander.test.tsx)
- [frontend/lib/src/components/elements/Expander/Expander.tsx](frontend/lib/src/components/elements/Expander/Expander.tsx)
- [frontend/lib/src/components/elements/Expander/styled-components.ts](frontend/lib/src/components/elements/Expander/styled-components.ts)
- [frontend/lib/src/components/elements/Popover/Popover.test.tsx](frontend/lib/src/components/elements/Popover/Popover.test.tsx)
- [frontend/lib/src/components/elements/Popover/Popover.tsx](frontend/lib/src/components/elements/Popover/Popover.tsx)
- [frontend/lib/src/components/elements/Popover/styled-components.ts](frontend/lib/src/components/elements/Popover/styled-components.ts)
- [frontend/lib/src/components/elements/Tabs/Tabs.test.tsx](frontend/lib/src/components/elements/Tabs/Tabs.test.tsx)
- [frontend/lib/src/components/elements/Tabs/Tabs.tsx](frontend/lib/src/components/elements/Tabs/Tabs.tsx)
- [frontend/lib/src/components/elements/Toast/Toast.test.tsx](frontend/lib/src/components/elements/Toast/Toast.test.tsx)
- [frontend/lib/src/components/elements/Toast/Toast.tsx](frontend/lib/src/components/elements/Toast/Toast.tsx)
- [frontend/lib/src/components/elements/Toast/toastQueue.ts](frontend/lib/src/components/elements/Toast/toastQueue.ts)
- [frontend/lib/src/components/shared/Base/styled-components.ts](frontend/lib/src/components/shared/Base/styled-components.ts)
- [frontend/lib/src/components/shared/Dropdown/Selectbox.styled.ts](frontend/lib/src/components/shared/Dropdown/Selectbox.styled.ts)
- [frontend/lib/src/components/widgets/DataFrame/ReadOnlyGrid.tsx](frontend/lib/src/components/widgets/DataFrame/ReadOnlyGrid.tsx)
- [frontend/lib/src/components/widgets/MenuButton/MenuButton.test.tsx](frontend/lib/src/components/widgets/MenuButton/MenuButton.test.tsx)
- [frontend/lib/src/components/widgets/MenuButton/MenuButton.tsx](frontend/lib/src/components/widgets/MenuButton/MenuButton.tsx)
- [frontend/lib/src/components/widgets/MenuButton/styled-components.ts](frontend/lib/src/components/widgets/MenuButton/styled-components.ts)
- [frontend/lib/src/render-tree/visitors/ClearStaleNodeVisitor.test.ts](frontend/lib/src/render-tree/visitors/ClearStaleNodeVisitor.test.ts)
- [frontend/lib/src/render-tree/visitors/ClearStaleNodeVisitor.ts](frontend/lib/src/render-tree/visitors/ClearStaleNodeVisitor.ts)
- [frontend/lib/src/render-tree/visitors/ElementsSetVisitor.test.ts](frontend/lib/src/render-tree/visitors/ElementsSetVisitor.test.ts)
- [frontend/lib/src/render-tree/visitors/ElementsSetVisitor.ts](frontend/lib/src/render-tree/visitors/ElementsSetVisitor.ts)
- [frontend/lib/src/render-tree/visitors/FilterMainScriptElementsVisitor.test.ts](frontend/lib/src/render-tree/visitors/FilterMainScriptElementsVisitor.test.ts)
- [frontend/lib/src/render-tree/visitors/FilterMainScriptElementsVisitor.ts](frontend/lib/src/render-tree/visitors/FilterMainScriptElementsVisitor.ts)
- [frontend/lib/src/render-tree/visitors/GetNodeByDeltaPathVisitor.test.ts](frontend/lib/src/render-tree/visitors/GetNodeByDeltaPathVisitor.test.ts)
- [frontend/lib/src/render-tree/visitors/GetNodeByDeltaPathVisitor.ts](frontend/lib/src/render-tree/visitors/GetNodeByDeltaPathVisitor.ts)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/layouts.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/layouts.md)
- [lib/streamlit/elements/layouts.py](lib/streamlit/elements/layouts.py)
- [lib/streamlit/elements/lib/mutable_expander_container.py](lib/streamlit/elements/lib/mutable_expander_container.py)
- [lib/streamlit/elements/lib/mutable_popover_container.py](lib/streamlit/elements/lib/mutable_popover_container.py)
- [lib/streamlit/elements/lib/mutable_tab_container.py](lib/streamlit/elements/lib/mutable_tab_container.py)
- [lib/streamlit/runtime/forward_msg_queue.py](lib/streamlit/runtime/forward_msg_queue.py)
- [lib/tests/streamlit/elements/layouts_test.py](lib/tests/streamlit/elements/layouts_test.py)
- [lib/tests/streamlit/runtime/forward_msg_queue_test.py](lib/tests/streamlit/runtime/forward_msg_queue_test.py)
- [lib/tests/streamlit/typing/expander_container_types.py](lib/tests/streamlit/typing/expander_container_types.py)
- [lib/tests/streamlit/typing/popover_container_types.py](lib/tests/streamlit/typing/popover_container_types.py)
- [lib/tests/streamlit/typing/tab_container_types.py](lib/tests/streamlit/typing/tab_container_types.py)
- [proto/streamlit/proto/Block.proto](proto/streamlit/proto/Block.proto)

</details>



This page covers Streamlit's layout component system, which provides container elements that organize and structure the user interface. Layout components include containers, columns, tabs, expanders, popovers, and dialogs that control how other elements are arranged and displayed.

For information about the core element rendering system that works within these layouts, see [6.1. Element System & st.write](). For details about individual widget components, see [7. Widget System]().

## Overview & Architecture Overview

Streamlit's layout components provide flexible containers that organize UI elements using CSS flexbox layouts. The system consists of several main component types, each serving different organizational purposes:

| Component | Purpose | Key Features |
|-----------|---------|--------------|
`st.container()` | General-purpose container | Flexbox layout, borders, scrolling, horizontal mode |
`st.columns()` | Side-by-side layout | Relative sizing (weights), gap control, vertical alignment |
`st.tabs()` | Tabbed interface | Multiple content panels with Markdown labels |
`st.expander()` | Collapsible content | Expandable/collapsible with icons and state persistence |
`st.popover()` | Popup content | Button-triggered overlay with help tooltips |
`@st.dialog` | Modal dialogs | Full-screen modal with backdrop and fragment execution |
`st.form()` | Batching container | Groups widgets for atomic submission |

All layout components are implemented through `LayoutsMixin` (`lib/streamlit/elements/layouts.py`) and `FormMixin` (`lib/streamlit/elements/form.py`), emitting protobuf `Block` messages (`proto/streamlit/proto/Block.proto`) that are rendered on the frontend by `Block.tsx` (`frontend/lib/src/components/core/Block/Block.tsx`).

### Code Entity Mapping: Backend to Frontend

The following diagram bridges natural language concepts to concrete code entities across the Python backend, protocol buffer definitions, and React frontend components.

**Diagram: Layout Entity Mapping**
```mermaid
graph TD
    subgraph "Python Backend [lib/streamlit/elements/layouts.py]()"
        LayoutsMixin["LayoutsMixin.container()"]
        ColumnsMethod["LayoutsMixin.columns()"]
        ExpanderMethod["LayoutsMixin.expander()"]
        TabsMethod["LayoutsMixin.tabs()"]
        PopoverMethod["LayoutsMixin.popover()"]
    end
    
    subgraph "Protobuf [proto/streamlit/proto/Block.proto]()"
        FlexProto["Block.FlexContainer"]
        ColProto["Block.Column"]
        ExpProto["Block.Expandable"]
        TabProto["Block.TabContainer"]
        PopoverProto["Block.Popover"]
    end
    
    subgraph "Frontend Components [frontend/lib/src/components/core/Block/Block.tsx]()"
        FlexBox["FlexBoxContainer"]
        StyledCol["StyledColumn"]
        ExpanderComp["Expander"]
        TabsComp["Tabs"]
        PopoverComp["Popover"]
    end
    
    LayoutsMixin --> FlexProto
    ColumnsMethod --> ColProto
    ExpanderMethod --> ExpProto
    TabsMethod --> TabProto
    PopoverMethod --> PopoverProto
    
    FlexProto --> FlexBox
    ColProto --> StyledCol
    ExpProto --> ExpanderComp
    TabProto --> TabsComp
    PopoverProto --> PopoverComp
```

Sources: `[lib/streamlit/elements/layouts.py:116-131]()`, `[proto/streamlit/proto/Block.proto:23-210]`, `[frontend/lib/src/components/core/Block/Block.tsx:175-210]()`

---

## Container System

### st.container()

The `container()` function creates flexible layout containers using CSS flexbox `[lib/streamlit/elements/layouts.py:118-131]()`. It supports both vertical and horizontal orientations via `horizontal=True`.

- **Implementation Details:** Sizing is managed via `WidthConfig` and `HeightConfig` `[proto/streamlit/proto/Block.proto:41-42]()`. Alignment maps `horizontal_alignment` and `vertical_alignment` to flexbox properties via `get_justify` and `get_align` `[lib/streamlit/elements/lib/layout_utils.py:28-36]()`.
- **Scrolling & Borders:** If a fixed pixel height is provided, `ContainerContentsWrapper` applies `overflow: auto` and conditionally renders a border `[frontend/lib/src/components/core/Block/Block.tsx:128-169]()`.

### st.columns()

Columns place elements side-by-side. The backend calculates relative weights based on `spec` (either an integer or a sequence of numbers/weights) `[lib/streamlit/elements/layouts.py:76-76]()`.

**Diagram: Column Weight Calculation & Rendering**
```mermaid
graph LR
    subgraph "Python Backend [lib/streamlit/elements/layouts.py]()"
        Spec["columns(spec=[3, 1])"] --> Sum["Total Weight Sum = 4"]
        Sum --> W1["Column 1 Weight = 0.75"]
        Sum --> W2["Column 2 Weight = 0.25"]
    end
    
    subgraph "Frontend Styles [frontend/lib/src/components/core/Block/styled-components.ts]()"
        W1 --> Calc1["StyledColumn calc(75% - gap)"]
        W2 --> Calc2["StyledColumn calc(25% - gap)"]
        Calc1 --> Flex["flex: 1 1 width"]
        Calc2 --> Flex
    end
```

Sources: `[lib/streamlit/elements/layouts.py:76-76]()`, `[frontend/lib/src/components/core/Block/styled-components.ts:158-185]()`

---

## Tab System

`st.tabs()` creates a row of clickable tabs managed by `Tabs` `[frontend/lib/src/components/elements/Tabs/Tabs.tsx:86-86]()`.

- **State Management & Persistence:** Uses `_TabsSerde` for active tab serialization `[lib/streamlit/elements/layouts.py:104-114]()`. Passively keyed tabs persist the active tab label in `elementStates` via `widgetMgr.getElementState()` `[frontend/lib/src/components/elements/Tabs/Tabs.tsx:62-71]()`.
- **Query Parameter Binding:** `useQueryParamBinding` synchronizes tab selection with URL query parameters when `bind="query-params"` is active `[frontend/lib/src/components/elements/Tabs/Tabs.tsx:127-134]()`.

Sources: `[lib/streamlit/elements/layouts.py:104-114]`, `[frontend/lib/src/components/elements/Tabs/Tabs.tsx:62-134]()`

---

## Expandable Components

### st.expander() & st.status

Expanders and status containers allow users to toggle content visibility `[frontend/lib/src/components/elements/Expander/Expander.tsx:144-152]()`.

- **State & Serde:** `_ExpanderSerde` serializes and deserializes boolean expansion states `[lib/streamlit/elements/layouts.py:80-90]()`.
- **Status Progress States:** `st.status` sets progress states (`RUNNING`, `COMPLETE`, `ERROR`) encoded in `Block.Expandable.State` `[proto/streamlit/proto/Block.proto:112-117]()`, which the frontend maps to animated spinners or icons `[frontend/lib/src/components/elements/Expander/Expander.tsx:65-81]()`.

Sources: `[lib/streamlit/elements/layouts.py:80-90]`, `[proto/streamlit/proto/Block.proto:103-136]`, `[frontend/lib/src/components/elements/Expander/Expander.tsx:65-105]()`

---

## Popover System

`st.popover()` renders a button-triggered overlay containing a block of child elements `[frontend/lib/src/components/elements/Popover/Popover.tsx:106-114]()`.

- **Sizing & Viewport Clamping:** Uses `@floating-ui/react` with a custom `clampPopoverSize` utility to keep popovers within viewport bounds and prevent `min-width` overflow `[frontend/lib/src/components/elements/Popover/Popover.tsx:71-94]()`.
- **State Synchronization:** `useWidgetManagerElementState` and `useExecuteWhenChanged` sync open states programmatically via `st.session_state` `[frontend/lib/src/components/elements/Popover/Popover.tsx:124-155]()`.

Sources: `[lib/streamlit/elements/layouts.py:93-101]`, `[frontend/lib/src/components/elements/Popover/Popover.tsx:71-155]()`

---

## Dialog System

The `@st.dialog` decorator is a high-level layout utility creating modal overlays or full-height side drawers `[proto/streamlit/proto/Block.proto:138-164]()`.

- **Execution Isolation:** Dialogs register as fragments, ensuring that user interactions inside the dialog trigger a rerun limited to the dialog function scope.
- **Protobuf & Placement:** Serialized via `Block.Dialog` supporting `DialogWidth` (`SMALL`, `MEDIUM`, `LARGE`) and `DialogPosition` (`CENTER`, `LEFT`, `RIGHT`) `[proto/streamlit/proto/Block.proto:138-164]()`.

Sources: `[proto/streamlit/proto/Block.proto:138-164]()`

---

## Layout Utilities & Gap Sizes

Streamlit uses a standardized `GapSize` enum to ensure consistent spacing across columns and containers `[frontend/lib/src/components/core/Block/styled-components.ts:39-66]()`.

| Proto Enum | Theme Spacing | Description |
|------------|---------------|-------------|
`SMALL` | `theme.spacing.lg` | Default gap for columns |
`MEDIUM` | `theme.spacing.threeXL` | Medium gap spacing |
`LARGE` | `theme.spacing.fourXL` | Large gap spacing |
`NONE` | `theme.spacing.none` | Zero spacing |

Sources: `[frontend/lib/src/components/core/Block/styled-components.ts:39-66]()`

---

## Data Flow: Layout Rendering

The following diagram illustrates the complete execution and rendering data flow for layout blocks from Python API invocation down to DOM attachment.

**Diagram: Layout Rendering Data Flow**
```mermaid
graph TD
    subgraph "Python Execution [lib/streamlit/elements/layouts.py]()"
        UserAPI["st.container() / st.columns()"] --> LayoutMixin["LayoutsMixin method"]
        LayoutMixin --> DeltaGen["DeltaGenerator adds Block Proto"]
    end
    
    subgraph "Serialization & Transport"
        DeltaGen --> ForwardMsg["ForwardMsg queue"]
    end
    
    subgraph "Frontend Rendering [frontend/lib/src/components/core/Block/Block.tsx]()"
        ForwardMsg --> AppRoot["App.tsx / elementTree"]
        AppRoot --> BlockRenderer["RenderNodeVisitor / Block.tsx"]
        BlockRenderer --> FlexContainer["FlexBoxContainer / StyledColumn"]
        FlexContainer --> DOM["DOM Layout & Paint"]
    end
```

Sources: `[lib/streamlit/elements/layouts.py:116-131]()`, `[frontend/lib/src/components/core/Block/Block.tsx:77-118]()`, `[frontend/lib/src/components/core/Block/styled-components.ts:87-195]()`

---

# Page: Media, Images & Tables

# Media, Images & Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/__snapshots__/linux/st_table_test/st_table-31[chromium].png](e2e_playwright/__snapshots__/linux/st_table_test/st_table-31[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_table_test/st_table-31[firefox].png](e2e_playwright/__snapshots__/linux/st_table_test/st_table-31[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_table_test/st_table-31[webkit].png](e2e_playwright/__snapshots__/linux/st_table_test/st_table-31[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_table_test/st_table-styler_tooltip[chromium].png](e2e_playwright/__snapshots__/linux/st_table_test/st_table-styler_tooltip[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_table_test/st_table-styler_tooltip[firefox].png](e2e_playwright/__snapshots__/linux/st_table_test/st_table-styler_tooltip[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_table_test/st_table-styler_tooltip[webkit].png](e2e_playwright/__snapshots__/linux/st_table_test/st_table-styler_tooltip[webkit].png)
- [e2e_playwright/custom_components/component_errors_test.py](e2e_playwright/custom_components/component_errors_test.py)
- [e2e_playwright/st_audio.py](e2e_playwright/st_audio.py)
- [e2e_playwright/st_audio_test.py](e2e_playwright/st_audio_test.py)
- [e2e_playwright/st_components_v1.py](e2e_playwright/st_components_v1.py)
- [e2e_playwright/st_components_v1_test.py](e2e_playwright/st_components_v1_test.py)
- [e2e_playwright/st_iframe.py](e2e_playwright/st_iframe.py)
- [e2e_playwright/st_iframe_test.py](e2e_playwright/st_iframe_test.py)
- [e2e_playwright/st_image.py](e2e_playwright/st_image.py)
- [e2e_playwright/st_image_test.py](e2e_playwright/st_image_test.py)
- [e2e_playwright/st_pyplot.py](e2e_playwright/st_pyplot.py)
- [e2e_playwright/st_pyplot_test.py](e2e_playwright/st_pyplot_test.py)
- [e2e_playwright/st_table.py](e2e_playwright/st_table.py)
- [e2e_playwright/st_table_test.py](e2e_playwright/st_table_test.py)
- [e2e_playwright/st_video.py](e2e_playwright/st_video.py)
- [e2e_playwright/st_video_test.py](e2e_playwright/st_video_test.py)
- [frontend/lib/src/FileUploadClient.test.ts](frontend/lib/src/FileUploadClient.test.ts)
- [frontend/lib/src/components/elements/Audio/Audio.test.tsx](frontend/lib/src/components/elements/Audio/Audio.test.tsx)
- [frontend/lib/src/components/elements/Audio/Audio.tsx](frontend/lib/src/components/elements/Audio/Audio.tsx)
- [frontend/lib/src/components/elements/IFrame/IFrame.test.tsx](frontend/lib/src/components/elements/IFrame/IFrame.test.tsx)
- [frontend/lib/src/components/elements/IFrame/IFrame.tsx](frontend/lib/src/components/elements/IFrame/IFrame.tsx)
- [frontend/lib/src/components/elements/ImageList/ImageList.test.tsx](frontend/lib/src/components/elements/ImageList/ImageList.test.tsx)
- [frontend/lib/src/components/elements/ImageList/ImageList.tsx](frontend/lib/src/components/elements/ImageList/ImageList.tsx)
- [frontend/lib/src/components/elements/Table/Table.test.tsx](frontend/lib/src/components/elements/Table/Table.test.tsx)
- [frontend/lib/src/components/elements/Table/Table.tsx](frontend/lib/src/components/elements/Table/Table.tsx)
- [frontend/lib/src/components/elements/Video/Video.test.tsx](frontend/lib/src/components/elements/Video/Video.test.tsx)
- [frontend/lib/src/components/elements/Video/Video.tsx](frontend/lib/src/components/elements/Video/Video.tsx)
- [frontend/lib/src/components/widgets/CustomComponent/ComponentInstance.test.tsx](frontend/lib/src/components/widgets/CustomComponent/ComponentInstance.test.tsx)
- [frontend/lib/src/components/widgets/CustomComponent/ComponentInstance.tsx](frontend/lib/src/components/widgets/CustomComponent/ComponentInstance.tsx)
- [frontend/lib/src/components/widgets/CustomComponent/ComponentRegistry.ts](frontend/lib/src/components/widgets/CustomComponent/ComponentRegistry.ts)
- [frontend/lib/src/components/widgets/CustomComponent/componentUtils.test.ts](frontend/lib/src/components/widgets/CustomComponent/componentUtils.test.ts)
- [frontend/lib/src/components/widgets/CustomComponent/componentUtils.tsx](frontend/lib/src/components/widgets/CustomComponent/componentUtils.tsx)
- [frontend/lib/src/dataframes/pandasStylerUtils.test.ts](frontend/lib/src/dataframes/pandasStylerUtils.test.ts)
- [frontend/lib/src/dataframes/pandasStylerUtils.ts](frontend/lib/src/dataframes/pandasStylerUtils.ts)
- [lib/streamlit/elements/iframe.py](lib/streamlit/elements/iframe.py)
- [lib/streamlit/elements/image.py](lib/streamlit/elements/image.py)
- [lib/streamlit/elements/lib/image_utils.py](lib/streamlit/elements/lib/image_utils.py)
- [lib/streamlit/elements/media.py](lib/streamlit/elements/media.py)
- [lib/streamlit/elements/pyplot.py](lib/streamlit/elements/pyplot.py)
- [lib/streamlit/elements/table.py](lib/streamlit/elements/table.py)
- [lib/tests/streamlit/elements/audio_test.py](lib/tests/streamlit/elements/audio_test.py)
- [lib/tests/streamlit/elements/help_test.py](lib/tests/streamlit/elements/help_test.py)
- [lib/tests/streamlit/elements/iframe_test.py](lib/tests/streamlit/elements/iframe_test.py)
- [lib/tests/streamlit/elements/image_test.py](lib/tests/streamlit/elements/image_test.py)
- [lib/tests/streamlit/elements/pyplot_test.py](lib/tests/streamlit/elements/pyplot_test.py)
- [lib/tests/streamlit/elements/table_test.py](lib/tests/streamlit/elements/table_test.py)
- [lib/tests/streamlit/elements/video_test.py](lib/tests/streamlit/elements/video_test.py)
- [lib/tests/streamlit/typing/audio_types.py](lib/tests/streamlit/typing/audio_types.py)
- [lib/tests/streamlit/typing/iframe_types.py](lib/tests/streamlit/typing/iframe_types.py)
- [lib/tests/streamlit/typing/image_types.py](lib/tests/streamlit/typing/image_types.py)
- [lib/tests/streamlit/typing/pyplot_types.py](lib/tests/streamlit/typing/pyplot_types.py)
- [lib/tests/streamlit/typing/table_types.py](lib/tests/streamlit/typing/table_types.py)
- [lib/tests/streamlit/typing/video_types.py](lib/tests/streamlit/typing/video_types.py)
- [proto/streamlit/proto/Audio.proto](proto/streamlit/proto/Audio.proto)
- [proto/streamlit/proto/Components.proto](proto/streamlit/proto/Components.proto)
- [proto/streamlit/proto/IFrame.proto](proto/streamlit/proto/IFrame.proto)
- [proto/streamlit/proto/Image.proto](proto/streamlit/proto/Image.proto)
- [proto/streamlit/proto/Table.proto](proto/streamlit/proto/Table.proto)
- [proto/streamlit/proto/Video.proto](proto/streamlit/proto/Video.proto)

</details>



This page covers the architecture, data flow, serialization, and rendering of media, image, table, and embedding elements in Streamlit. This includes `st.image`, `st.pyplot`, `st.audio`, `st.video`, `st.table`, and `st.components.v1.iframe`/`st.iframe`.

## Overview & Architecture

Streamlit's media and table subsystem processes various Python objects—such as NumPy arrays, PIL images, Matplotlib figures, binary file streams, bytes, and pandas DataFrames—normalizes them on the backend, stores binary assets via the media file storage handler, and transmits lightweight protocol buffer references to the TypeScript/React frontend where they are rendered using standard HTML5 elements (`<img>`, `<audio>`, `<video>`, `<table>`, `<iframe>`) or custom components.

```mermaid
graph TD
    subgraph "Python Backend Space"
        PY["User Script st.image / st.audio / st.video / st.pyplot / st.table"] --> UTILS["Marshalling & Validation lib/*_utils.py"]
        UTILS --> STORE["Media File Storage MemoryMediaFileStorage"]
        STORE --> PROTO["Protobuf Serialization ImageListProto / AudioProto / VideoProto / TableProto"]
    end

    PROTO -->|ForwardMsg via WebSocket| FE["TypeScript / React Frontend Space"]

    subgraph "Frontend Rendering Space"
        FE --> IM["ImageList.tsx"]
        FE --> AU["Audio.tsx"]
        FE --> VI["Video.tsx"]
        FE --> TA["Table.tsx"]
        FE --> IF["IFrame.tsx"]
    end
```

Sources: [lib/streamlit/elements/image.py](), [lib/streamlit/elements/media.py](), [lib/streamlit/elements/pyplot.py](), [frontend/lib/src/components/elements/ImageList/ImageList.tsx](), [frontend/lib/src/components/elements/Audio/Audio.tsx](), [frontend/lib/src/components/elements/Video/Video.tsx]()

---

## Images (`st.image`) & Matplotlib (`st.pyplot`)

### Image Processing Pipeline
Images passed to `st.image` can take many forms: URLs, local file paths (`str` or `Path`), SVG strings, PIL Image objects, or NumPy arrays (`npt.NDArray`). 
1. **Marshalling**: `ImageMixin.image` [lib/streamlit/elements/image.py:] delegates processing to `marshall_images` in `lib/streamlit/elements/lib/image_utils.py`.
2. **Channel & Type Conversion**: NumPy arrays are checked for channels (`RGB` vs `BGR`) and value ranges. If `clamp=True`, pixel values are bounded to `[0, 255]`. Otherwise, out-of-range values trigger a `StreamlitAPIException`.
3. **Encoding & Storage**: Non-URL, non-file images are converted into bytes via PIL or NumPy helpers (`_np_array_to_bytes`, `_pil_to_bytes`), assigned a content-hashed file ID, and registered with `MemoryMediaFileStorage`.
4. **Protobuf Generation**: An `ImageListProto` is populated containing repeated `ImageProto` entries with URLs pointing to the media endpoint (`/media/...`) along with width configurations (`WidthConfigProto`).

### Matplotlib Integration (`st.pyplot`)
`PyplotMixin.pyplot` [lib/streamlit/elements/pyplot.py:] accepts a Matplotlib `Figure` object. It enforces that `fig` is explicitly provided (preventing thread-safety bugs associated with global pyplot state). It serializes the figure using `fig.savefig()` with sensible defaults:
- `bbox_inches="tight"`
- `dpi=200`
- `format="png"`

The resulting byte buffer is then passed directly through the `st.image` marshalling pipeline.

```mermaid
graph TD
    subgraph "Image & Pyplot Backend"
        FIG["matplotlib.figure.Figure"] --> SAVE["fig.savefig() bbox_inches='tight', dpi=200"]
        NP["numpy.ndarray / PIL.Image"] --> NORM["marshall_images() / _np_array_to_bytes()"]
        SAVE --> BUF["io.BytesIO PNG Buffer"]
        BUF --> STORE["MemoryMediaFileStorage"]
        NORM --> STORE
        STORE --> PROTO["ImageListProto"]
    end

    PROTO --> FE["ImageList.tsx"]
    FE --> DOM["<img src='/media/...' />"]
```

Sources: [lib/streamlit/elements/image.py](), [lib/streamlit/elements/pyplot.py](), [lib/streamlit/elements/lib/image_utils.py](), [frontend/lib/src/components/elements/ImageList/ImageList.tsx]()

---

## Audio & Video Media Handling (`st.audio`, `st.video`)

### Audio Handling
`MediaMixin.audio` [lib/streamlit/elements/media.py:] supports `str`, `Path`, `bytes`, `BytesIO`, or NumPy waveforms. 
- **Parameters**: Supports `start_time`, `end_time` (parsed via `time_to_seconds` supporting floats, integers, strings, or `timedelta` objects), `loop`, `autoplay`, and `alt` tags.
- **Frontend Component**: Rendered by `Audio.tsx`, which maps properties onto HTML5 `<audio controls>` elements with accessibility attributes (`aria-label`) derived from `alt`.

### Video Handling
`MediaMixin.video` processes local/remote files, numpy arrays, or external provider links (such as YouTube).
- **Subtitles**: Subtitle tracks (`SubtitleData`) are processed and validated.
- **Frontend Component**: Rendered by `Video.tsx` [frontend/lib/src/components/elements/Video/Video.tsx:]. It manages custom synchronization logic for `startTime`, `endTime`, `loop`, and error checking on subtitle source URLs via `endpoints.checkSourceUrlResponse()`.

```mermaid
graph TD
    subgraph "Media Backend"
        MFILE["MediaData: Path / Bytes / URL / Array"] --> MTIME["Time Parsing: start_time / end_time"]
        MTIME --> MPROTO["AudioProto / VideoProto"]
    end

    MPROTO --> MFE["Frontend Elements: Audio.tsx / Video.tsx"]
    MFE --> HTML["HTML5 <audio> / <video> & YouTube Embeds"]
```

Sources: [lib/streamlit/elements/media.py](), [frontend/lib/src/components/elements/Audio/Audio.tsx](), [frontend/lib/src/components/elements/Video/Video.tsx]()

---

## Tables (`st.table`)

`TableMixin.table` [lib/streamlit/elements/table.py:] renders static, styled tabular data.
- **Data Conversion**: Dataframes, lists, or dictionaries are converted into Arrow tables or serialized structures via `dataframe_util`.
- **Serialization**: Transmitted via `TableProto` to the frontend `Table.tsx` component [frontend/lib/src/components/elements/Table/Table.tsx:].
- **Styling**: Unlike `st.dataframe` (which provides interactive data grids via the Arrow/Glide data editor architecture), `st.table` renders a clean, static HTML `<table>` with fixed styling and sticky headers.

Sources: [lib/streamlit/elements/table.py](), [frontend/lib/src/components/elements/Table/Table.tsx]()

---

## Iframe & HTML Embedding (`st.iframe`, `st.components.v1.iframe`, `st.components.v1.html`)

Embedded content is managed via `IframeMixin` [lib/streamlit/elements/iframe.py:].
- **URL vs HTML Content**: `st.iframe` accepts remote URLs or local file paths (`pathlib.Path`). HTML strings can be embedded via `st.components.v1.html` or `st.iframe` (using `srcdoc`).
- **Protobuf & Layout**: Encoded into `IFrameProto` and dispatched with a `LayoutConfig` specifying width and height (defaulting to 150px height for legacy iframe compatibility).
- **Frontend Component**: Rendered by `IFrame.tsx` [frontend/lib/src/components/elements/IFrame/IFrame.tsx:] inside an HTML `<iframe>` sandbox with configurable `scrolling` and `tabindex` attributes.

```mermaid
graph TD
    subgraph "Embedding Backend"
        URL["URL string or pathlib.Path"] --> IPROTO["IFrameProto"]
        HTML["HTML string"] --> IPROTO
        IPROTO --> LCONF["LayoutConfig width/height"]
    end

    LCONF --> IFFE["IFrame.tsx"]
    IFFE --> SANDBOX["HTML <iframe> Sandbox / srcdoc"]
```

Sources: [lib/streamlit/elements/iframe.py](), [frontend/lib/src/components/elements/IFrame/IFrame.tsx]()

---

# Page: Widget System

# Widget System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/__snapshots__/linux/st_select_slider_test/st_select_slider-dynamic_updated[chromium].png](e2e_playwright/__snapshots__/linux/st_select_slider_test/st_select_slider-dynamic_updated[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_select_slider_test/st_select_slider-dynamic_updated[webkit].png](e2e_playwright/__snapshots__/linux/st_select_slider_test/st_select_slider-dynamic_updated[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_select_slider_test/st_select_slider-markdown_in_options[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_select_slider_test/st_select_slider-markdown_in_options[dark_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_select_slider_test/st_select_slider-markdown_in_options[dark_theme-firefox].png](e2e_playwright/__snapshots__/linux/st_select_slider_test/st_select_slider-markdown_in_options[dark_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/st_select_slider_test/st_select_slider-markdown_in_options[light_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_select_slider_test/st_select_slider-markdown_in_options[light_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_select_slider_test/st_select_slider-markdown_in_options[light_theme-firefox].png](e2e_playwright/__snapshots__/linux/st_select_slider_test/st_select_slider-markdown_in_options[light_theme-firefox].png)
- [e2e_playwright/bidi_components/basics_test.py](e2e_playwright/bidi_components/basics_test.py)
- [e2e_playwright/shared/input_utils.py](e2e_playwright/shared/input_utils.py)
- [e2e_playwright/st_select_slider.py](e2e_playwright/st_select_slider.py)
- [e2e_playwright/st_select_slider_test.py](e2e_playwright/st_select_slider_test.py)
- [e2e_playwright/st_slider.py](e2e_playwright/st_slider.py)
- [e2e_playwright/st_slider_test.py](e2e_playwright/st_slider_test.py)
- [frontend/lib/src/WidgetStateManager.test.ts](frontend/lib/src/WidgetStateManager.test.ts)
- [frontend/lib/src/WidgetStateManager.ts](frontend/lib/src/WidgetStateManager.ts)
- [frontend/lib/src/components/elements/PlotlyChart/utils.test.ts](frontend/lib/src/components/elements/PlotlyChart/utils.test.ts)
- [frontend/lib/src/components/widgets/Slider/Slider.test.tsx](frontend/lib/src/components/widgets/Slider/Slider.test.tsx)
- [frontend/lib/src/components/widgets/Slider/Slider.tsx](frontend/lib/src/components/widgets/Slider/Slider.tsx)
- [frontend/lib/src/hooks/useBasicWidgetState.test.ts](frontend/lib/src/hooks/useBasicWidgetState.test.ts)
- [frontend/lib/src/hooks/useBasicWidgetState.ts](frontend/lib/src/hooks/useBasicWidgetState.ts)
- [frontend/lib/src/hooks/useQueryParamBinding.test.ts](frontend/lib/src/hooks/useQueryParamBinding.test.ts)
- [frontend/lib/src/hooks/useQueryParamBinding.ts](frontend/lib/src/hooks/useQueryParamBinding.ts)
- [lib/streamlit/commands/execution_control.py](lib/streamlit/commands/execution_control.py)
- [lib/streamlit/elements/widgets/button.py](lib/streamlit/elements/widgets/button.py)
- [lib/streamlit/elements/widgets/camera_input.py](lib/streamlit/elements/widgets/camera_input.py)
- [lib/streamlit/elements/widgets/checkbox.py](lib/streamlit/elements/widgets/checkbox.py)
- [lib/streamlit/elements/widgets/color_picker.py](lib/streamlit/elements/widgets/color_picker.py)
- [lib/streamlit/elements/widgets/file_uploader.py](lib/streamlit/elements/widgets/file_uploader.py)
- [lib/streamlit/elements/widgets/multiselect.py](lib/streamlit/elements/widgets/multiselect.py)
- [lib/streamlit/elements/widgets/number_input.py](lib/streamlit/elements/widgets/number_input.py)
- [lib/streamlit/elements/widgets/radio.py](lib/streamlit/elements/widgets/radio.py)
- [lib/streamlit/elements/widgets/select_slider.py](lib/streamlit/elements/widgets/select_slider.py)
- [lib/streamlit/elements/widgets/selectbox.py](lib/streamlit/elements/widgets/selectbox.py)
- [lib/streamlit/elements/widgets/slider.py](lib/streamlit/elements/widgets/slider.py)
- [lib/streamlit/elements/widgets/text_widgets.py](lib/streamlit/elements/widgets/text_widgets.py)
- [lib/streamlit/elements/widgets/time_widgets.py](lib/streamlit/elements/widgets/time_widgets.py)
- [lib/tests/streamlit/commands/execution_control_test.py](lib/tests/streamlit/commands/execution_control_test.py)
- [lib/tests/streamlit/elements/date_input_test.py](lib/tests/streamlit/elements/date_input_test.py)
- [lib/tests/streamlit/elements/radio_test.py](lib/tests/streamlit/elements/radio_test.py)
- [lib/tests/streamlit/elements/select_slider_test.py](lib/tests/streamlit/elements/select_slider_test.py)
- [lib/tests/streamlit/elements/selectbox_test.py](lib/tests/streamlit/elements/selectbox_test.py)
- [lib/tests/streamlit/elements/slider_test.py](lib/tests/streamlit/elements/slider_test.py)
- [lib/tests/streamlit/elements/time_input_test.py](lib/tests/streamlit/elements/time_input_test.py)
- [lib/tests/streamlit/typing/select_slider_types.py](lib/tests/streamlit/typing/select_slider_types.py)
- [lib/tests/streamlit/typing/slider_types.py](lib/tests/streamlit/typing/slider_types.py)
- [proto/streamlit/proto/Slider.proto](proto/streamlit/proto/Slider.proto)

</details>



## Purpose and Scope

The Widget System provides interactive UI components that allow users to input data and trigger actions in Streamlit applications. This document covers widget ID generation, state management, and the complete widget lifecycle from backend Python APIs to frontend React components.

This page provides a high-level overview of the widget system. For detailed implementation and registration policies, see [Widget Architecture & Registration](#7.1). For frontend React component implementations and protobuf definitions, see [Frontend Widget Components](#7.2). For specialized data-editing widgets, see [DataFrames & Data Editor](#7.3).

## Architecture Overview

The widget system uses a client-server architecture where Python backend components communicate with React frontend components via Protocol Buffers. Widget state is synchronized bidirectionally through `WidgetStateManager` on both ends (`[frontend/lib/src/WidgetStateManager.ts:47-69]()`).

Title: High-Level Widget Architecture
```mermaid
graph TB
    subgraph "Python Backend"
        API["st.button()<br/>st.number_input()<br/>st.slider()"]
        MIXINS["ButtonMixin<br/>NumberInputMixin<br/>SliderMixin"]
        SERDE["ButtonSerde<br/>NumberInputSerde<br/>SliderSerde"]
        REG["register_widget()"]
        WSM_BE["WidgetStateManager"]
        PROTO_BE["Button_pb2.py<br/>NumberInput_pb2.py<br/>Slider_pb2.py"]
    end
    
    subgraph "Frontend React"
        COMP["Button.tsx<br/>NumberInput.tsx<br/>Slider.tsx"]
        WSM_FE["WidgetStateManager.ts"]
        PROTO_FE["Protobuf Parsing"]
        RENDER["DOM Rendering"]
    end
    
    subgraph "Communication"
        WS["WebSocket"]
        FM["ForwardMsg"]
        BM["BackMsg"]
    end
    
    API --> MIXINS
    MIXINS --> SERDE
    SERDE --> REG
    REG --> WSM_BE
    WSM_BE --> PROTO_BE
    PROTO_BE --> FM
    FM --> WS
    
    WS --> PROTO_FE
    PROTO_FE --> COMP
    COMP --> WSM_FE
    WSM_FE --> RENDER
    
    RENDER --> BM
    BM --> WS
    WS --> WSM_BE
```
Sources: [lib/streamlit/elements/widgets/button.py:133-151](), [lib/streamlit/elements/widgets/number_input.py:69-101](), [frontend/lib/src/WidgetStateManager.ts:47-69]()

## Widget ID Generation and Deduplication

Widget identity is critical for state management. Each widget receives a unique ID through `compute_and_register_element_id()`, which ensures no duplicate IDs exist in the same script run.

Title: Widget ID Generation Flow
```mermaid
graph TB
    API["st.button(\"Click me\")"]
    COMPUTE["compute_and_register_element_id()"]
    HASH["Hash widget parameters"]
    CHECK["Check for duplicate ID"]
    REGISTER["register_widget()"]
    ERROR["Raise StreamlitDuplicateElementId"]
    SUCCESS["Return widget ID"]
    
    API --> COMPUTE
    COMPUTE --> HASH
    HASH --> CHECK
    CHECK -->|"Duplicate found"| ERROR
    CHECK -->|"Unique ID"| REGISTER
    REGISTER --> SUCCESS
```
Sources: [lib/streamlit/elements/lib/utils.py:40-44](), [lib/streamlit/elements/widgets/button.py:135-182]()

For details on ID collision policies and deduplication registries, see [Widget Architecture & Registration](#7.1).

## Backend Widget Implementation

Backend widgets are implemented as mixin classes extending `DeltaGenerator`. Each widget category defines parameter validators, serialization logic, and state handlers.

Title: DeltaGenerator Widget Mixins
```mermaid
graph TB
    DG["DeltaGenerator"]
    
    subgraph "Input Widgets"
        BUTTON["ButtonMixin"]
        NUMBER["NumberInputMixin"]
        TEXT["TextWidgetsMixin"]
        TIME["TimeWidgetsMixin"]
        CHECKBOX["CheckboxMixin"]
        COLOR["ColorPickerMixin"]
    end
    
    subgraph "Selection Widgets"
        SELECT["SelectboxMixin"]
        MULTI["MultiSelectMixin"]
        RADIO["RadioMixin"]
        SLIDER["SliderMixin"]
    end
    
    DG --> BUTTON
    DG --> NUMBER
    DG --> TEXT
    DG --> TIME
    DG --> CHECKBOX
    DG --> COLOR
    DG --> SELECT
    DG --> MULTI
    DG --> RADIO
    DG --> SLIDER
```
Sources: [lib/streamlit/elements/widgets/button.py:133-152](), [lib/streamlit/elements/widgets/number_input.py:103-133](), [lib/streamlit/elements/widgets/slider.py:96-116]()

Each widget type implements a `Serde` (Serializer/Deserializer) class that handles conversion between Python values and wire format data types.

| Widget Type | Serde Class | File Location | Data Type |
|-------------|-------------|---------------|-----------|
| Button | `ButtonSerde` | `lib/streamlit/elements/widgets/button.py` | `bool` |
| NumberInput | `NumberInputSerde` | `lib/streamlit/elements/widgets/number_input.py` | `int` / `float` |
| Slider | `SliderSerde` | `lib/streamlit/elements/widgets/slider.py` | scalar / sequence |
| MultiSelect | `MultiSelectSerde` | `lib/streamlit/elements/widgets/multiselect.py` | `list[str]` |
| Selectbox | `SelectboxSerde` | `lib/streamlit/elements/widgets/selectbox.py` | `str` |
| Radio | `RadioSerde` | `lib/streamlit/elements/widgets/radio.py` | `str` |
| FileUploader | `FileUploaderSerde` | `lib/streamlit/elements/widgets/file_uploader.py` | `FileUploaderState` |

Sources: [lib/streamlit/elements/widgets/button.py:124-131](), [lib/streamlit/elements/widgets/number_input.py:72-101](), [lib/streamlit/elements/widgets/multiselect.py:92-171](), [lib/streamlit/elements/widgets/file_uploader.py:107-152]()

## Widget Lifecycle and State Management

A widget's lifecycle spans script execution, client-side interaction, message transmission via WebSockets, and state updates through `WidgetStateManager`.

Title: Widget Creation Sequence
```mermaid
sequenceDiagram
    participant USER as "st.button('Click')"
    participant MIXIN as "ButtonMixin.button()"
    participant POLICY as "check_widget_policies()"
    participant ID_GEN as "compute_and_register_element_id()"
    participant REG as "register_widget()"
    participant SERDE as "ButtonSerde"
    participant WSM as "WidgetStateManager"
    
    USER->>MIXIN: button(label, key, on_click)
    MIXIN->>POLICY: check_widget_policies()
    POLICY-->>MIXIN: Validation passed
    MIXIN->>ID_GEN: compute_and_register_element_id()
    ID_GEN-->>MIXIN: widget_id
    MIXIN->>REG: register_widget(widget_id, ...)
    REG->>SERDE: Create/Use serde
    REG->>WSM: Register widget state
    WSM-->>REG: Current value
    REG-->>MIXIN: widget_value
```
Sources: [lib/streamlit/elements/widgets/button.py:133-152](), [lib/streamlit/runtime/state/__init__.py:53]()

For complete details on state synchronization, see [Widget Architecture & Registration](#7.1). For frontend event handling hooks, see [Frontend Widget Components](#7.2).

## Child Pages

- [Widget Architecture & Registration](#7.1) — Widget ID generation, deduplication, registry, policies, and integration with forms and fragments.
- [Frontend Widget Components](#7.2) — React implementations of widgets and their protobuf definitions.
- [DataFrames & Data Editor](#7.3) — `st.dataframe` and `st.data_editor`, Arrow serialization, configuration, and editing systems.

---

# Page: Widget Architecture & Registration

# Widget Architecture & Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/e2e_playwright.mdc](.cursor/rules/e2e_playwright.mdc)
- [.cursor/rules/python_lib.mdc](.cursor/rules/python_lib.mdc)
- [.cursor/rules/python_tests.mdc](.cursor/rules/python_tests.mdc)
- [.github/instructions/e2e_playwright.instructions.md](.github/instructions/e2e_playwright.instructions.md)
- [.github/instructions/python_lib.instructions.md](.github/instructions/python_lib.instructions.md)
- [.github/instructions/python_tests.instructions.md](.github/instructions/python_tests.instructions.md)
- [e2e_playwright/AGENTS.md](e2e_playwright/AGENTS.md)
- [e2e_playwright/__snapshots__/linux/st_form_test/st_form-content_width[chromium].png](e2e_playwright/__snapshots__/linux/st_form_test/st_form-content_width[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_form_test/st_form-height_container[chromium].png](e2e_playwright/__snapshots__/linux/st_form_test/st_form-height_container[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_form_test/st_form-height_container[firefox].png](e2e_playwright/__snapshots__/linux/st_form_test/st_form-height_container[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_form_test/st_form-height_container[webkit].png](e2e_playwright/__snapshots__/linux/st_form_test/st_form-height_container[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_form_test/st_form-submit_button_just_help[chromium].png](e2e_playwright/__snapshots__/linux/st_form_test/st_form-submit_button_just_help[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_form_test/st_form-with_dataframe_toolbar[chromium].png](e2e_playwright/__snapshots__/linux/st_form_test/st_form-with_dataframe_toolbar[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_form_test/st_form-with_dataframe_toolbar[firefox].png](e2e_playwright/__snapshots__/linux/st_form_test/st_form-with_dataframe_toolbar[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_form_test/st_form-with_dataframe_toolbar[webkit].png](e2e_playwright/__snapshots__/linux/st_form_test/st_form-with_dataframe_toolbar[webkit].png)
- [e2e_playwright/load_testing/README.md](e2e_playwright/load_testing/README.md)
- [e2e_playwright/st_form.py](e2e_playwright/st_form.py)
- [e2e_playwright/st_form_test.py](e2e_playwright/st_form_test.py)
- [frontend/README.md](frontend/README.md)
- [frontend/lib/src/components/core/FormsContext.tsx](frontend/lib/src/components/core/FormsContext.tsx)
- [frontend/lib/src/components/widgets/Form/Form.test.tsx](frontend/lib/src/components/widgets/Form/Form.test.tsx)
- [frontend/lib/src/components/widgets/Form/Form.tsx](frontend/lib/src/components/widgets/Form/Form.tsx)
- [frontend/lib/src/components/widgets/Form/styled-components.ts](frontend/lib/src/components/widgets/Form/styled-components.ts)
- [frontend/lib/src/hooks/useWidgetManagerElementState.test.tsx](frontend/lib/src/hooks/useWidgetManagerElementState.test.tsx)
- [frontend/lib/src/hooks/useWidgetManagerElementState.tsx](frontend/lib/src/hooks/useWidgetManagerElementState.tsx)
- [lib/streamlit/AGENTS.md](lib/streamlit/AGENTS.md)
- [lib/streamlit/commands/execution_control.py](lib/streamlit/commands/execution_control.py)
- [lib/streamlit/elements/form.py](lib/streamlit/elements/form.py)
- [lib/streamlit/elements/lib/policies.py](lib/streamlit/elements/lib/policies.py)
- [lib/streamlit/elements/widgets/button.py](lib/streamlit/elements/widgets/button.py)
- [lib/streamlit/elements/widgets/camera_input.py](lib/streamlit/elements/widgets/camera_input.py)
- [lib/streamlit/elements/widgets/checkbox.py](lib/streamlit/elements/widgets/checkbox.py)
- [lib/streamlit/elements/widgets/color_picker.py](lib/streamlit/elements/widgets/color_picker.py)
- [lib/streamlit/elements/widgets/file_uploader.py](lib/streamlit/elements/widgets/file_uploader.py)
- [lib/streamlit/elements/widgets/multiselect.py](lib/streamlit/elements/widgets/multiselect.py)
- [lib/streamlit/elements/widgets/number_input.py](lib/streamlit/elements/widgets/number_input.py)
- [lib/streamlit/elements/widgets/radio.py](lib/streamlit/elements/widgets/radio.py)
- [lib/streamlit/elements/widgets/select_slider.py](lib/streamlit/elements/widgets/select_slider.py)
- [lib/streamlit/elements/widgets/selectbox.py](lib/streamlit/elements/widgets/selectbox.py)
- [lib/streamlit/elements/widgets/slider.py](lib/streamlit/elements/widgets/slider.py)
- [lib/streamlit/elements/widgets/text_widgets.py](lib/streamlit/elements/widgets/text_widgets.py)
- [lib/streamlit/elements/widgets/time_widgets.py](lib/streamlit/elements/widgets/time_widgets.py)
- [lib/streamlit/errors.py](lib/streamlit/errors.py)
- [lib/streamlit/runtime/metrics_util.py](lib/streamlit/runtime/metrics_util.py)
- [lib/streamlit/runtime/state/session_state_proxy.py](lib/streamlit/runtime/state/session_state_proxy.py)
- [lib/tests/AGENTS.md](lib/tests/AGENTS.md)
- [lib/tests/streamlit/commands/execution_control_test.py](lib/tests/streamlit/commands/execution_control_test.py)
- [lib/tests/streamlit/elements/date_input_test.py](lib/tests/streamlit/elements/date_input_test.py)
- [lib/tests/streamlit/elements/element_policies_test.py](lib/tests/streamlit/elements/element_policies_test.py)
- [lib/tests/streamlit/elements/radio_test.py](lib/tests/streamlit/elements/radio_test.py)
- [lib/tests/streamlit/elements/select_slider_test.py](lib/tests/streamlit/elements/select_slider_test.py)
- [lib/tests/streamlit/elements/selectbox_test.py](lib/tests/streamlit/elements/selectbox_test.py)
- [lib/tests/streamlit/elements/slider_test.py](lib/tests/streamlit/elements/slider_test.py)
- [lib/tests/streamlit/elements/time_input_test.py](lib/tests/streamlit/elements/time_input_test.py)
- [lib/tests/streamlit/errors_test.py](lib/tests/streamlit/errors_test.py)
- [lib/tests/streamlit/form_test.py](lib/tests/streamlit/form_test.py)
- [lib/tests/streamlit/runtime/metrics_util_test.py](lib/tests/streamlit/runtime/metrics_util_test.py)
- [lib/tests/streamlit/typing/README.md](lib/tests/streamlit/typing/README.md)
- [lib/tests/streamlit/typing/feedback_types.py](lib/tests/streamlit/typing/feedback_types.py)

</details>



The widget architecture in Streamlit manages the lifecycle of interactive elements, from their definition in Python to their state synchronization across script reruns. This system handles unique ID generation, value serialization/deserialization (`Serde`), policy checks, and integration with Session State, forms, and fragments.

## 1. Widget Architecture Overview

Streamlit widgets are implemented as mixin classes (e.g., `ButtonMixin`, `NumberInputMixin`, `SliderMixin`) that are composed into the `DeltaGenerator` class [lib/streamlit/elements/widgets/button.py:133](), [lib/streamlit/elements/widgets/number_input.py:103](), [lib/streamlit/elements/widgets/slider.py](). When a user calls a widget function, the backend executes a sequence of validation, ID computation, state registration, and protobuf message generation.

### System Entity Map: Widget Execution Flow

This diagram associates natural language concepts with code entities responsible for the widget lifecycle.

```mermaid
graph TD
    UserScript["User Script"] --> Mixin["ButtonMixin / SliderMixin"]
    Mixin --> IDGen["compute_and_register_element_id"]
    Mixin --> Policy["check_widget_policies"]
    Mixin --> Reg["register_widget"]
    Reg --> Serde["ButtonSerde / SliderSerde"]
    Reg --> SState["SessionState / WStates"]
    Mixin --> Proto["ButtonProto / SliderProto"]
```
Sources: [lib/streamlit/elements/widgets/button.py:133-151](), [lib/streamlit/elements/lib/utils.py:41-44](), [lib/streamlit/elements/lib/policies.py:35-37]()

---

## 2. Widget ID Generation & Deduplication

Every widget requires a unique element ID. If a developer does not supply an explicit `key`, Streamlit computes an automatic ID based on the widget type, position, and static arguments [lib/streamlit/elements/lib/utils.py:41-44]().

### ID Components
1. **User Key**: An optional explicit `key` argument passed by the developer [lib/streamlit/elements/lib/utils.py:40]().
2. **Widget Type**: The specific command category (e.g., `"button"`, `"slider"`).
3. **Form ID**: When created inside an `st.form`, the form ID is injected via `current_form_id` to namespace the widget [lib/streamlit/elements/lib/form_utils.py:35-36]().
4. **Content Hash**: A hash computed from static parameters (like `label`, `min_value`, `max_value`) to detect structural alterations [lib/streamlit/elements/lib/utils.py:41-44]().

### Deduplication and Exceptions
Streamlit enforces uniqueness per execution run. If two elements share the same auto-generated ID or explicit key without disambiguation, specific exception classes are raised:
* `StreamlitDuplicateElementId`: Raised when auto-generated IDs collide [lib/streamlit/errors.py:131-141]().
* `StreamlitDuplicateElementKey`: Raised when explicit user keys collide [lib/streamlit/errors.py:147-154]().

Sources: [lib/streamlit/elements/lib/utils.py:39-44](), [lib/streamlit/errors.py:131-154](), [lib/streamlit/elements/lib/form_utils.py:35-36]()

---

## 3. The Registry System & Session State

Widgets are registered through `register_widget`, which coordinates between the active `ScriptRunContext`, `WStates`, and the widget's serializer (`Serde`) [lib/streamlit/runtime/state/widgets.py:67-73]().

### Data Flow: State Retrieval and Registration

```mermaid
sequenceDiagram
    participant DG as DeltaGenerator
    participant REG as register_widget
    participant WS as WStates
    participant SRD as Serde

    DG->>REG: "register_widget(element_id, ...)"
    REG->>WS: "Get current value for ID"
    alt Value exists in WS
        WS->>REG: "Return existing value"
    else First run or Reset
        REG->>SRD: "deserialize(None)"
        SRD-->>REG: "Default value"
        REG->>WS: "Initialize state"
    end
    REG-->>DG: "Return WidgetStateResult"
```
Sources: [lib/streamlit/runtime/state/widgets.py:67-73](), [lib/streamlit/runtime/state/session_state.py:120-194]()

---

## 4. Widget Serde (Serialization/Deserialization)

Each interactive widget implements a `Serde` data class that standardizes bidirectional conversion between Python objects and frontend protocol buffer types.

### Serde Implementation Summary

| Widget | Serde Class | Core Transformation Logic |
| :--- | :--- | :--- |
| **Button** | `ButtonSerde` | Direct boolean toggle representation [lib/streamlit/elements/widgets/button.py:125-131]() |
| **Slider** | `SliderSerde` | Temporal types (`date`, `time`, `datetime`) serialized to/from microsecond integer offsets |
| **NumberInput** | `NumberInputSerde` | Enforces type limits (`INT`/`FLOAT`) and bounds validation [lib/streamlit/elements/widgets/number_input.py:73-100]() |
| **Selectbox** | `SelectboxSerde` | Maps option objects to formatted strings and indices |

Sources: [lib/streamlit/elements/widgets/button.py:125-131](), [lib/streamlit/elements/widgets/number_input.py:73-100](), [lib/streamlit/elements/widgets/slider.py]()

---

## 5. Forms and Fragments Integration

### Forms (`st.form`)
Widgets instantiated inside a form context are batched. Their state updates and callbacks are deferred until `st.form_submit_button` is invoked [lib/streamlit/elements/form.py:51-67](). 
* `is_in_form()` checks containment, disallowing standalone triggers like `st.button` or `st.download_button` inside forms [lib/streamlit/elements/lib/form_utils.py:35-36](), [lib/streamlit/elements/form.py:79]().

### Fragments (`@st.fragment`)
Fragments isolate partial script reruns:
* `_new_fragment_id_queue()` resolves targeted rerun scopes (such as `scope="fragment"` or explicit fragment keys) [lib/streamlit/commands/execution_control.py:103-124]().
* Stale widget states are pruned selectively during fragment execution cycles without resetting the outer app session state.

Sources: [lib/streamlit/elements/form.py:50-84](), [lib/streamlit/elements/lib/form_utils.py:35-36](), [lib/streamlit/commands/execution_control.py:103-160]()

---

## 6. Widget Callbacks & Policy Enforcement

Widgets can accept callback hooks (`on_change` or `on_click`) along with optional `args` and `kwargs` [lib/streamlit/elements/widgets/button.py:140-142]().

### Policy Checking
Before registration, `check_widget_policies()` evaluates execution contexts (such as caching rules or illegal layout nesting) to raise appropriate exceptions like `StreamlitAPIException` if a widget is invoked inside an invalid scope [lib/streamlit/elements/lib/policies.py:35-37]().

Sources: [lib/streamlit/elements/widgets/button.py:133-142](), [lib/streamlit/elements/lib/policies.py:35-37]()

---

# Page: Frontend Widget Components

# Frontend Widget Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/__snapshots__/linux/st_audio_input_test/st_audio_input-width_300px[chromium].png](e2e_playwright/__snapshots__/linux/st_audio_input_test/st_audio_input-width_300px[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_audio_input_test/st_audio_input-width_300px[firefox].png](e2e_playwright/__snapshots__/linux/st_audio_input_test/st_audio_input-width_300px[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_audio_input_test/st_audio_input-width_stretch[chromium].png](e2e_playwright/__snapshots__/linux/st_audio_input_test/st_audio_input-width_stretch[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_audio_input_test/st_audio_input-width_stretch[firefox].png](e2e_playwright/__snapshots__/linux/st_audio_input_test/st_audio_input-width_stretch[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_color_picker_test/st_color_picker-dynamic_initial[chromium].png](e2e_playwright/__snapshots__/linux/st_color_picker_test/st_color_picker-dynamic_initial[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_color_picker_test/st_color_picker-dynamic_updated[chromium].png](e2e_playwright/__snapshots__/linux/st_color_picker_test/st_color_picker-dynamic_updated[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_color_picker_test/st_color_picker-popover[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_color_picker_test/st_color_picker-popover[dark_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_color_picker_test/st_color_picker-popover[dark_theme-firefox].png](e2e_playwright/__snapshots__/linux/st_color_picker_test/st_color_picker-popover[dark_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/st_color_picker_test/st_color_picker-popover[dark_theme-webkit].png](e2e_playwright/__snapshots__/linux/st_color_picker_test/st_color_picker-popover[dark_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/st_color_picker_test/st_color_picker-popover[light_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_color_picker_test/st_color_picker-popover[light_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_color_picker_test/st_color_picker-popover[light_theme-firefox].png](e2e_playwright/__snapshots__/linux/st_color_picker_test/st_color_picker-popover[light_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/st_date_input_test/st_date_input-dynamic_initial[chromium].png](e2e_playwright/__snapshots__/linux/st_date_input_test/st_date_input-dynamic_initial[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_date_input_test/st_date_input-dynamic_initial[firefox].png](e2e_playwright/__snapshots__/linux/st_date_input_test/st_date_input-dynamic_initial[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_date_input_test/st_date_input-dynamic_updated[chromium].png](e2e_playwright/__snapshots__/linux/st_date_input_test/st_date_input-dynamic_updated[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_date_input_test/st_date_input-dynamic_updated[firefox].png](e2e_playwright/__snapshots__/linux/st_date_input_test/st_date_input-dynamic_updated[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_datetime_input_test/st_datetime_input-dropdown[chromium].png](e2e_playwright/__snapshots__/linux/st_datetime_input_test/st_datetime_input-dropdown[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_datetime_input_test/st_datetime_input-dropdown[firefox].png](e2e_playwright/__snapshots__/linux/st_datetime_input_test/st_datetime_input-dropdown[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_datetime_input_test/st_datetime_input-dropdown[webkit].png](e2e_playwright/__snapshots__/linux/st_datetime_input_test/st_datetime_input-dropdown[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_feedback_test/st_feedback-dynamic_initial[chromium].png](e2e_playwright/__snapshots__/linux/st_feedback_test/st_feedback-dynamic_initial[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_feedback_test/st_feedback-dynamic_initial[firefox].png](e2e_playwright/__snapshots__/linux/st_feedback_test/st_feedback-dynamic_initial[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_feedback_test/st_feedback-dynamic_updated[chromium].png](e2e_playwright/__snapshots__/linux/st_feedback_test/st_feedback-dynamic_updated[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_feedback_test/st_feedback-dynamic_updated[firefox].png](e2e_playwright/__snapshots__/linux/st_feedback_test/st_feedback-dynamic_updated[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_number_input_test/st_number_input-value_none_min_1[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_number_input_test/st_number_input-value_none_min_1[dark_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_page_link_test/st_page_link-custom-theme[chromium].png](e2e_playwright/__snapshots__/linux/st_page_link_test/st_page_link-custom-theme[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_page_link_test/st_page_link-custom-theme[firefox].png](e2e_playwright/__snapshots__/linux/st_page_link_test/st_page_link-custom-theme[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_page_link_test/st_page_link-custom-theme[webkit].png](e2e_playwright/__snapshots__/linux/st_page_link_test/st_page_link-custom-theme[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_radio_test/st_radio-hidden_label[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_radio_test/st_radio-hidden_label[dark_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_radio_test/st_radio-hidden_label[dark_theme-firefox].png](e2e_playwright/__snapshots__/linux/st_radio_test/st_radio-hidden_label[dark_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/st_radio_test/st_radio-option_hover[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_radio_test/st_radio-option_hover[dark_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_radio_test/st_radio-option_hover[dark_theme-firefox].png](e2e_playwright/__snapshots__/linux/st_radio_test/st_radio-option_hover[dark_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/st_radio_test/st_radio-option_hover[dark_theme-webkit].png](e2e_playwright/__snapshots__/linux/st_radio_test/st_radio-option_hover[dark_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/st_radio_test/st_radio-option_hover[light_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_radio_test/st_radio-option_hover[light_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_radio_test/st_radio-option_hover[light_theme-firefox].png](e2e_playwright/__snapshots__/linux/st_radio_test/st_radio-option_hover[light_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/st_radio_test/st_radio-option_hover[light_theme-webkit].png](e2e_playwright/__snapshots__/linux/st_radio_test/st_radio-option_hover[light_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/st_time_input_test/st_time_input-dynamic_initial[chromium].png](e2e_playwright/__snapshots__/linux/st_time_input_test/st_time_input-dynamic_initial[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_time_input_test/st_time_input-dynamic_initial[firefox].png](e2e_playwright/__snapshots__/linux/st_time_input_test/st_time_input-dynamic_initial[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_time_input_test/st_time_input-dynamic_initial[webkit].png](e2e_playwright/__snapshots__/linux/st_time_input_test/st_time_input-dynamic_initial[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_time_input_test/st_time_input-dynamic_updated[chromium].png](e2e_playwright/__snapshots__/linux/st_time_input_test/st_time_input-dynamic_updated[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_time_input_test/st_time_input-dynamic_updated[firefox].png](e2e_playwright/__snapshots__/linux/st_time_input_test/st_time_input-dynamic_updated[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_time_input_test/st_time_input-dynamic_updated[webkit].png](e2e_playwright/__snapshots__/linux/st_time_input_test/st_time_input-dynamic_updated[webkit].png)
- [e2e_playwright/shared/app_utils.py](e2e_playwright/shared/app_utils.py)
- [e2e_playwright/st_audio_input.py](e2e_playwright/st_audio_input.py)
- [e2e_playwright/st_audio_input_test.py](e2e_playwright/st_audio_input_test.py)
- [e2e_playwright/st_button.py](e2e_playwright/st_button.py)
- [e2e_playwright/st_button_test.py](e2e_playwright/st_button_test.py)
- [e2e_playwright/st_camera_input.py](e2e_playwright/st_camera_input.py)
- [e2e_playwright/st_camera_input_test.py](e2e_playwright/st_camera_input_test.py)
- [e2e_playwright/st_chat_input.py](e2e_playwright/st_chat_input.py)
- [e2e_playwright/st_chat_input_test.py](e2e_playwright/st_chat_input_test.py)
- [e2e_playwright/st_checkbox.py](e2e_playwright/st_checkbox.py)
- [e2e_playwright/st_checkbox_test.py](e2e_playwright/st_checkbox_test.py)
- [e2e_playwright/st_color_picker.py](e2e_playwright/st_color_picker.py)
- [e2e_playwright/st_color_picker_test.py](e2e_playwright/st_color_picker_test.py)
- [e2e_playwright/st_date_input.py](e2e_playwright/st_date_input.py)
- [e2e_playwright/st_date_input_test.py](e2e_playwright/st_date_input_test.py)
- [e2e_playwright/st_datetime_input.py](e2e_playwright/st_datetime_input.py)
- [e2e_playwright/st_datetime_input_test.py](e2e_playwright/st_datetime_input_test.py)
- [e2e_playwright/st_download_button.py](e2e_playwright/st_download_button.py)
- [e2e_playwright/st_download_button_test.py](e2e_playwright/st_download_button_test.py)
- [e2e_playwright/st_feedback.py](e2e_playwright/st_feedback.py)
- [e2e_playwright/st_feedback_test.py](e2e_playwright/st_feedback_test.py)
- [e2e_playwright/st_link_button.py](e2e_playwright/st_link_button.py)
- [e2e_playwright/st_link_button_test.py](e2e_playwright/st_link_button_test.py)
- [e2e_playwright/st_multiselect.py](e2e_playwright/st_multiselect.py)
- [e2e_playwright/st_multiselect_test.py](e2e_playwright/st_multiselect_test.py)
- [e2e_playwright/st_number_input.py](e2e_playwright/st_number_input.py)
- [e2e_playwright/st_number_input_test.py](e2e_playwright/st_number_input_test.py)
- [e2e_playwright/st_page_link.py](e2e_playwright/st_page_link.py)
- [e2e_playwright/st_page_link_test.py](e2e_playwright/st_page_link_test.py)
- [e2e_playwright/st_pills.py](e2e_playwright/st_pills.py)
- [e2e_playwright/st_pills_test.py](e2e_playwright/st_pills_test.py)
- [e2e_playwright/st_radio.py](e2e_playwright/st_radio.py)
- [e2e_playwright/st_radio_test.py](e2e_playwright/st_radio_test.py)
- [e2e_playwright/st_segmented_control.py](e2e_playwright/st_segmented_control.py)
- [e2e_playwright/st_segmented_control_test.py](e2e_playwright/st_segmented_control_test.py)
- [e2e_playwright/st_selectbox.py](e2e_playwright/st_selectbox.py)
- [e2e_playwright/st_selectbox_test.py](e2e_playwright/st_selectbox_test.py)
- [e2e_playwright/st_text_area.py](e2e_playwright/st_text_area.py)
- [e2e_playwright/st_text_area_test.py](e2e_playwright/st_text_area_test.py)
- [e2e_playwright/st_text_input.py](e2e_playwright/st_text_input.py)
- [e2e_playwright/st_text_input_test.py](e2e_playwright/st_text_input_test.py)
- [e2e_playwright/st_time_input.py](e2e_playwright/st_time_input.py)
- [e2e_playwright/st_time_input_test.py](e2e_playwright/st_time_input_test.py)
- [e2e_playwright/st_toggle.py](e2e_playwright/st_toggle.py)
- [e2e_playwright/st_toggle_test.py](e2e_playwright/st_toggle_test.py)
- [frontend/lib/src/components/elements/LinkButton/LinkButton.test.tsx](frontend/lib/src/components/elements/LinkButton/LinkButton.test.tsx)
- [frontend/lib/src/components/elements/LinkButton/LinkButton.tsx](frontend/lib/src/components/elements/LinkButton/LinkButton.tsx)
- [frontend/lib/src/components/elements/LinkButton/styled-components.ts](frontend/lib/src/components/elements/LinkButton/styled-components.ts)
- [frontend/lib/src/components/elements/PageLink/PageLink.test.tsx](frontend/lib/src/components/elements/PageLink/PageLink.test.tsx)
- [frontend/lib/src/components/elements/PageLink/PageLink.tsx](frontend/lib/src/components/elements/PageLink/PageLink.tsx)
- [frontend/lib/src/components/elements/PageLink/styled-components.ts](frontend/lib/src/components/elements/PageLink/styled-components.ts)
- [frontend/lib/src/components/shared/BaseButton/BaseButton.tsx](frontend/lib/src/components/shared/BaseButton/BaseButton.tsx)
- [frontend/lib/src/components/shared/BaseButton/BaseButtonTooltip.test.tsx](frontend/lib/src/components/shared/BaseButton/BaseButtonTooltip.test.tsx)
- [frontend/lib/src/components/shared/BaseButton/BaseButtonTooltip.tsx](frontend/lib/src/components/shared/BaseButton/BaseButtonTooltip.tsx)
- [frontend/lib/src/components/shared/BaseButton/DynamicButtonLabel.test.tsx](frontend/lib/src/components/shared/BaseButton/DynamicButtonLabel.test.tsx)
- [frontend/lib/src/components/shared/BaseButton/DynamicButtonLabel.tsx](frontend/lib/src/components/shared/BaseButton/DynamicButtonLabel.tsx)
- [frontend/lib/src/components/shared/BaseButton/styled-components.ts](frontend/lib/src/components/shared/BaseButton/styled-components.ts)
- [frontend/lib/src/components/shared/BaseColorPicker/BaseColorPicker.test.tsx](frontend/lib/src/components/shared/BaseColorPicker/BaseColorPicker.test.tsx)
- [frontend/lib/src/components/shared/BaseColorPicker/BaseColorPicker.tsx](frontend/lib/src/components/shared/BaseColorPicker/BaseColorPicker.tsx)
- [frontend/lib/src/components/shared/BaseColorPicker/styled-components.ts](frontend/lib/src/components/shared/BaseColorPicker/styled-components.ts)
- [frontend/lib/src/components/shared/Checkbox/toggleTrackStyles.test.ts](frontend/lib/src/components/shared/Checkbox/toggleTrackStyles.test.ts)
- [frontend/lib/src/components/shared/Checkbox/toggleTrackStyles.ts](frontend/lib/src/components/shared/Checkbox/toggleTrackStyles.ts)
- [frontend/lib/src/components/shared/Dropdown/Selectbox.test.tsx](frontend/lib/src/components/shared/Dropdown/Selectbox.test.tsx)
- [frontend/lib/src/components/shared/Dropdown/Selectbox.tsx](frontend/lib/src/components/shared/Dropdown/Selectbox.tsx)
- [frontend/lib/src/components/shared/Radio/Radio.test.tsx](frontend/lib/src/components/shared/Radio/Radio.test.tsx)
- [frontend/lib/src/components/shared/Radio/Radio.tsx](frontend/lib/src/components/shared/Radio/Radio.tsx)
- [frontend/lib/src/components/shared/Radio/styled-components.tsx](frontend/lib/src/components/shared/Radio/styled-components.tsx)
- [frontend/lib/src/components/widgets/AudioInput/AudioInput.tsx](frontend/lib/src/components/widgets/AudioInput/AudioInput.tsx)
- [frontend/lib/src/components/widgets/AudioInput/styled-components.ts](frontend/lib/src/components/widgets/AudioInput/styled-components.ts)
- [frontend/lib/src/components/widgets/Button/Button.test.tsx](frontend/lib/src/components/widgets/Button/Button.test.tsx)
- [frontend/lib/src/components/widgets/Button/Button.tsx](frontend/lib/src/components/widgets/Button/Button.tsx)
- [frontend/lib/src/components/widgets/ButtonGroup/ButtonGroup.test.tsx](frontend/lib/src/components/widgets/ButtonGroup/ButtonGroup.test.tsx)
- [frontend/lib/src/components/widgets/ButtonGroup/ButtonGroup.tsx](frontend/lib/src/components/widgets/ButtonGroup/ButtonGroup.tsx)
- [frontend/lib/src/components/widgets/CameraInput/CameraInputButton.test.tsx](frontend/lib/src/components/widgets/CameraInput/CameraInputButton.test.tsx)
- [frontend/lib/src/components/widgets/CameraInput/styled-components.ts](frontend/lib/src/components/widgets/CameraInput/styled-components.ts)
- [frontend/lib/src/components/widgets/ChatInput/ChatInput.test.tsx](frontend/lib/src/components/widgets/ChatInput/ChatInput.test.tsx)
- [frontend/lib/src/components/widgets/ChatInput/ChatInput.tsx](frontend/lib/src/components/widgets/ChatInput/ChatInput.tsx)
- [frontend/lib/src/components/widgets/ChatInput/fileUpload/ChatFileUploadButton.tsx](frontend/lib/src/components/widgets/ChatInput/fileUpload/ChatFileUploadButton.tsx)
- [frontend/lib/src/components/widgets/ChatInput/fileUpload/styled-components.ts](frontend/lib/src/components/widgets/ChatInput/fileUpload/styled-components.ts)
- [frontend/lib/src/components/widgets/ChatInput/styled-components.ts](frontend/lib/src/components/widgets/ChatInput/styled-components.ts)
- [frontend/lib/src/components/widgets/Checkbox/Checkbox.test.tsx](frontend/lib/src/components/widgets/Checkbox/Checkbox.test.tsx)
- [frontend/lib/src/components/widgets/Checkbox/Checkbox.tsx](frontend/lib/src/components/widgets/Checkbox/Checkbox.tsx)
- [frontend/lib/src/components/widgets/Checkbox/styled-components.tsx](frontend/lib/src/components/widgets/Checkbox/styled-components.tsx)
- [frontend/lib/src/components/widgets/ColorPicker/ColorPicker.test.tsx](frontend/lib/src/components/widgets/ColorPicker/ColorPicker.test.tsx)
- [frontend/lib/src/components/widgets/ColorPicker/ColorPicker.tsx](frontend/lib/src/components/widgets/ColorPicker/ColorPicker.tsx)
- [frontend/lib/src/components/widgets/DateInput/CalendarPopoverHeader.tsx](frontend/lib/src/components/widgets/DateInput/CalendarPopoverHeader.tsx)
- [frontend/lib/src/components/widgets/DateInput/DateInput.test.tsx](frontend/lib/src/components/widgets/DateInput/DateInput.test.tsx)
- [frontend/lib/src/components/widgets/DateInput/DateInput.tsx](frontend/lib/src/components/widgets/DateInput/DateInput.tsx)
- [frontend/lib/src/components/widgets/DateInput/RangeDateInput.tsx](frontend/lib/src/components/widgets/DateInput/RangeDateInput.tsx)
- [frontend/lib/src/components/widgets/DateInput/SingleDateInput.tsx](frontend/lib/src/components/widgets/DateInput/SingleDateInput.tsx)
- [frontend/lib/src/components/widgets/DateInput/dateInputUtils.test.ts](frontend/lib/src/components/widgets/DateInput/dateInputUtils.test.ts)
- [frontend/lib/src/components/widgets/DateInput/dateInputUtils.ts](frontend/lib/src/components/widgets/DateInput/dateInputUtils.ts)
- [frontend/lib/src/components/widgets/DateInput/styled-components.ts](frontend/lib/src/components/widgets/DateInput/styled-components.ts)
- [frontend/lib/src/components/widgets/DateTimeInput/DateTimeInput.test.tsx](frontend/lib/src/components/widgets/DateTimeInput/DateTimeInput.test.tsx)
- [frontend/lib/src/components/widgets/DateTimeInput/DateTimeInput.tsx](frontend/lib/src/components/widgets/DateTimeInput/DateTimeInput.tsx)
- [frontend/lib/src/components/widgets/DateTimeInput/SingleDateTimeInput.tsx](frontend/lib/src/components/widgets/DateTimeInput/SingleDateTimeInput.tsx)
- [frontend/lib/src/components/widgets/DateTimeInput/dateTimeInputUtils.test.ts](frontend/lib/src/components/widgets/DateTimeInput/dateTimeInputUtils.test.ts)
- [frontend/lib/src/components/widgets/DateTimeInput/dateTimeInputUtils.ts](frontend/lib/src/components/widgets/DateTimeInput/dateTimeInputUtils.ts)
- [frontend/lib/src/components/widgets/DateTimeInput/styled-components.ts](frontend/lib/src/components/widgets/DateTimeInput/styled-components.ts)
- [frontend/lib/src/components/widgets/DownloadButton/DownloadButton.test.tsx](frontend/lib/src/components/widgets/DownloadButton/DownloadButton.test.tsx)
- [frontend/lib/src/components/widgets/DownloadButton/DownloadButton.tsx](frontend/lib/src/components/widgets/DownloadButton/DownloadButton.tsx)
- [frontend/lib/src/components/widgets/FileUploader/FileDropzoneInstructions.test.tsx](frontend/lib/src/components/widgets/FileUploader/FileDropzoneInstructions.test.tsx)
- [frontend/lib/src/components/widgets/FileUploader/FileDropzoneInstructions.tsx](frontend/lib/src/components/widgets/FileUploader/FileDropzoneInstructions.tsx)
- [frontend/lib/src/components/widgets/Form/FormSubmitButton.test.tsx](frontend/lib/src/components/widgets/Form/FormSubmitButton.test.tsx)
- [frontend/lib/src/components/widgets/Form/FormSubmitButton.tsx](frontend/lib/src/components/widgets/Form/FormSubmitButton.tsx)
- [frontend/lib/src/components/widgets/Multiselect/Multiselect.test.tsx](frontend/lib/src/components/widgets/Multiselect/Multiselect.test.tsx)
- [frontend/lib/src/components/widgets/Multiselect/Multiselect.tsx](frontend/lib/src/components/widgets/Multiselect/Multiselect.tsx)
- [frontend/lib/src/components/widgets/Multiselect/styled-components.ts](frontend/lib/src/components/widgets/Multiselect/styled-components.ts)
- [frontend/lib/src/components/widgets/NumberInput/NumberInput.test.tsx](frontend/lib/src/components/widgets/NumberInput/NumberInput.test.tsx)
- [frontend/lib/src/components/widgets/NumberInput/NumberInput.tsx](frontend/lib/src/components/widgets/NumberInput/NumberInput.tsx)
- [frontend/lib/src/components/widgets/NumberInput/utils.test.ts](frontend/lib/src/components/widgets/NumberInput/utils.test.ts)
- [frontend/lib/src/components/widgets/NumberInput/utils.ts](frontend/lib/src/components/widgets/NumberInput/utils.ts)
- [frontend/lib/src/components/widgets/Radio/Radio.test.tsx](frontend/lib/src/components/widgets/Radio/Radio.test.tsx)
- [frontend/lib/src/components/widgets/Radio/Radio.tsx](frontend/lib/src/components/widgets/Radio/Radio.tsx)
- [frontend/lib/src/components/widgets/Selectbox/Selectbox.test.tsx](frontend/lib/src/components/widgets/Selectbox/Selectbox.test.tsx)
- [frontend/lib/src/components/widgets/Selectbox/Selectbox.tsx](frontend/lib/src/components/widgets/Selectbox/Selectbox.tsx)
- [frontend/lib/src/components/widgets/Slider/styled-components.ts](frontend/lib/src/components/widgets/Slider/styled-components.ts)
- [frontend/lib/src/components/widgets/TextArea/TextArea.test.tsx](frontend/lib/src/components/widgets/TextArea/TextArea.test.tsx)
- [frontend/lib/src/components/widgets/TextArea/TextArea.tsx](frontend/lib/src/components/widgets/TextArea/TextArea.tsx)
- [frontend/lib/src/components/widgets/TextInput/TextInput.test.tsx](frontend/lib/src/components/widgets/TextInput/TextInput.test.tsx)
- [frontend/lib/src/components/widgets/TextInput/TextInput.tsx](frontend/lib/src/components/widgets/TextInput/TextInput.tsx)
- [frontend/lib/src/components/widgets/TextInput/validation.test.ts](frontend/lib/src/components/widgets/TextInput/validation.test.ts)
- [frontend/lib/src/components/widgets/TextInput/validation.ts](frontend/lib/src/components/widgets/TextInput/validation.ts)
- [frontend/lib/src/components/widgets/TimeInput/TimeInput.test.tsx](frontend/lib/src/components/widgets/TimeInput/TimeInput.test.tsx)
- [frontend/lib/src/components/widgets/TimeInput/TimeInput.tsx](frontend/lib/src/components/widgets/TimeInput/TimeInput.tsx)
- [frontend/lib/src/hooks/useMultiselectFiltering.test.ts](frontend/lib/src/hooks/useMultiselectFiltering.test.ts)
- [frontend/lib/src/hooks/useMultiselectFiltering.ts](frontend/lib/src/hooks/useMultiselectFiltering.ts)
- [frontend/lib/src/theme/globalStyles.ts](frontend/lib/src/theme/globalStyles.ts)
- [frontend/lib/src/theme/primitives/radii.ts](frontend/lib/src/theme/primitives/radii.ts)
- [frontend/lib/src/util/uploadFiles.ts](frontend/lib/src/util/uploadFiles.ts)
- [lib/streamlit/elements/lib/options_selector_utils.py](lib/streamlit/elements/lib/options_selector_utils.py)
- [lib/streamlit/elements/widgets/audio_input.py](lib/streamlit/elements/widgets/audio_input.py)
- [lib/streamlit/elements/widgets/button_group.py](lib/streamlit/elements/widgets/button_group.py)
- [lib/streamlit/elements/widgets/chat.py](lib/streamlit/elements/widgets/chat.py)
- [lib/streamlit/runtime/download_data_util.py](lib/streamlit/runtime/download_data_util.py)
- [lib/streamlit/time_util.py](lib/streamlit/time_util.py)
- [lib/tests/streamlit/elements/audio_input_test.py](lib/tests/streamlit/elements/audio_input_test.py)
- [lib/tests/streamlit/elements/button_group_test.py](lib/tests/streamlit/elements/button_group_test.py)
- [lib/tests/streamlit/elements/button_test.py](lib/tests/streamlit/elements/button_test.py)
- [lib/tests/streamlit/elements/camera_input_test.py](lib/tests/streamlit/elements/camera_input_test.py)
- [lib/tests/streamlit/elements/chat_test.py](lib/tests/streamlit/elements/chat_test.py)
- [lib/tests/streamlit/elements/checkbox_test.py](lib/tests/streamlit/elements/checkbox_test.py)
- [lib/tests/streamlit/elements/color_picker_test.py](lib/tests/streamlit/elements/color_picker_test.py)
- [lib/tests/streamlit/elements/datetime_input_test.py](lib/tests/streamlit/elements/datetime_input_test.py)
- [lib/tests/streamlit/elements/download_button_test.py](lib/tests/streamlit/elements/download_button_test.py)
- [lib/tests/streamlit/elements/file_uploader_test.py](lib/tests/streamlit/elements/file_uploader_test.py)
- [lib/tests/streamlit/elements/lib/options_selector_utils_test.py](lib/tests/streamlit/elements/lib/options_selector_utils_test.py)
- [lib/tests/streamlit/elements/multiselect_test.py](lib/tests/streamlit/elements/multiselect_test.py)
- [lib/tests/streamlit/elements/number_input_test.py](lib/tests/streamlit/elements/number_input_test.py)
- [lib/tests/streamlit/elements/text_area_test.py](lib/tests/streamlit/elements/text_area_test.py)
- [lib/tests/streamlit/elements/text_input_test.py](lib/tests/streamlit/elements/text_input_test.py)
- [lib/tests/streamlit/elements/time_widgets_test.py](lib/tests/streamlit/elements/time_widgets_test.py)
- [lib/tests/streamlit/runtime/download_data_util_test.py](lib/tests/streamlit/runtime/download_data_util_test.py)
- [lib/tests/streamlit/time_util_test.py](lib/tests/streamlit/time_util_test.py)
- [lib/tests/streamlit/typing/button_types.py](lib/tests/streamlit/typing/button_types.py)
- [lib/tests/streamlit/typing/camera_input_types.py](lib/tests/streamlit/typing/camera_input_types.py)
- [lib/tests/streamlit/typing/checkbox_types.py](lib/tests/streamlit/typing/checkbox_types.py)
- [lib/tests/streamlit/typing/date_input_types.py](lib/tests/streamlit/typing/date_input_types.py)
- [lib/tests/streamlit/typing/multiselect_types.py](lib/tests/streamlit/typing/multiselect_types.py)
- [lib/tests/streamlit/typing/number_input_types.py](lib/tests/streamlit/typing/number_input_types.py)
- [lib/tests/streamlit/typing/pills_types.py](lib/tests/streamlit/typing/pills_types.py)
- [lib/tests/streamlit/typing/radio_types.py](lib/tests/streamlit/typing/radio_types.py)
- [lib/tests/streamlit/typing/segmented_control_types.py](lib/tests/streamlit/typing/segmented_control_types.py)
- [lib/tests/streamlit/typing/selectbox_types.py](lib/tests/streamlit/typing/selectbox_types.py)
- [lib/tests/streamlit/typing/text_area_types.py](lib/tests/streamlit/typing/text_area_types.py)
- [lib/tests/streamlit/typing/text_input_types.py](lib/tests/streamlit/typing/text_input_types.py)
- [lib/tests/streamlit/typing/time_input_types.py](lib/tests/streamlit/typing/time_input_types.py)
- [proto/streamlit/proto/AudioInput.proto](proto/streamlit/proto/AudioInput.proto)
- [proto/streamlit/proto/Button.proto](proto/streamlit/proto/Button.proto)
- [proto/streamlit/proto/ButtonGroup.proto](proto/streamlit/proto/ButtonGroup.proto)
- [proto/streamlit/proto/CameraInput.proto](proto/streamlit/proto/CameraInput.proto)
- [proto/streamlit/proto/ChatInput.proto](proto/streamlit/proto/ChatInput.proto)
- [proto/streamlit/proto/Checkbox.proto](proto/streamlit/proto/Checkbox.proto)
- [proto/streamlit/proto/DateInput.proto](proto/streamlit/proto/DateInput.proto)
- [proto/streamlit/proto/DownloadButton.proto](proto/streamlit/proto/DownloadButton.proto)
- [proto/streamlit/proto/FileUploader.proto](proto/streamlit/proto/FileUploader.proto)
- [proto/streamlit/proto/LinkButton.proto](proto/streamlit/proto/LinkButton.proto)
- [proto/streamlit/proto/MultiSelect.proto](proto/streamlit/proto/MultiSelect.proto)
- [proto/streamlit/proto/NumberInput.proto](proto/streamlit/proto/NumberInput.proto)
- [proto/streamlit/proto/PageLink.proto](proto/streamlit/proto/PageLink.proto)
- [proto/streamlit/proto/Radio.proto](proto/streamlit/proto/Radio.proto)
- [proto/streamlit/proto/Selectbox.proto](proto/streamlit/proto/Selectbox.proto)
- [proto/streamlit/proto/TextArea.proto](proto/streamlit/proto/TextArea.proto)
- [proto/streamlit/proto/TextInput.proto](proto/streamlit/proto/TextInput.proto)
- [proto/streamlit/proto/TimeInput.proto](proto/streamlit/proto/TimeInput.proto)

</details>



This page provides a technical deep dive into the React implementations of Streamlit widgets. These components are responsible for rendering the UI, managing ephemeral local state (e.g., as a user types), and synchronizing final values with the Python backend via the `WidgetStateManager`.

## Widget Architecture Overview

Frontend widgets are React functional components that receive element configurations from generated Protobuf classes. They utilize a standardized set of hooks to manage the lifecycle of a widget's value.

### Widget Component Hierarchy

The following diagram illustrates the relationship between the Protobuf definitions, the React components, and the shared infrastructure.

**Widget Entity Mapping**
```mermaid
graph TB
    subgraph "Protobuf Definitions (Natural Language -> Code)"
        PB_Number["NumberInput.proto"] --> NumberProto["NumberInput (class)"]
        PB_Text["TextInput.proto"] --> TextProto["TextInput (class)"]
        PB_Chat["ChatInput.proto"] --> ChatProto["ChatInput (class)"]
    end

    subgraph "React Components (Code Entity Space)"
        NumberInput["NumberInput.tsx"]
        TextInput["TextInput.tsx"]
        ChatInput["ChatInput.tsx"]
        Multiselect["Multiselect.tsx"]
    end

    subgraph "Shared Infrastructure"
        W_Mgr["WidgetStateManager.ts"]
        B_State["useBasicWidgetState.ts"]
        Label["WidgetLabel.tsx"]
        Instructions["InputInstructions.tsx"]
    end

    NumberProto -- "element prop" --> NumberInput
    TextProto -- "element prop" --> TextInput
    ChatProto -- "element prop" --> ChatInput

    NumberInput --> B_State
    TextInput --> B_State
    Multiselect --> B_State

    B_State --> W_Mgr
    NumberInput --> Label
    NumberInput --> Instructions
```
Sources: [frontend/lib/src/components/widgets/NumberInput/NumberInput.tsx:31-41](), [frontend/lib/src/components/widgets/Multiselect/Multiselect.tsx:38-55]()

## State Management and Synchronization

Streamlit widgets distinguish between **UI State** (ephemeral, like characters in a text box) and **Widget State** (the committed value sent to Python).

### The `useBasicWidgetState` Hook
Most widgets utilize `useBasicWidgetState` to abstract the complexities of synchronization. It requires implementation-specific functions to retrieve state, parse defaults, extract current values, and update the manager:
1. `getStateFromWidgetMgr`: Retrieves the current value from the `WidgetStateManager`.
2. `getDefaultStateFromProto`: Extracts the default value from the Protobuf message.
3. `getCurrStateFromProto`: Extracts the current value (if any) from the Protobuf message (used for `st.session_state` updates).
4. `updateWidgetMgrState`: Dispatches the new value to the `WidgetStateManager`.

Sources: [frontend/lib/src/components/widgets/Multiselect/Multiselect.tsx:104-138]()

### Data Flow Sequence
The following diagram tracks a value from user input to backend synchronization.

**Interaction to Backend Sync**
```mermaid
sequenceDiagram
    participant User
    participant React["Widget Component"]
    participant UIState["Local uiValue (useState)"]
    participant W_Mgr["WidgetStateManager"]
    participant Backend["Python Backend"]

    User->>React: "Types 'Hello'"
    React->>UIState: "setUiValue('Hello')"
    React->>React: "setDirty(true)"

    Note over React: "User presses Enter or Blurs"

    React->>React: "commitWidgetValue()"
    React->>React: "setDirty(false)"
    React->>W_Mgr: "setStringValue(element, 'Hello')"
    W_Mgr->>Backend: "BackMsg (BackMsg.proto)"
    Backend-->>React: "ForwardMsg (New element state)"
```
Sources: [frontend/lib/src/components/widgets/NumberInput/NumberInput.tsx:128-176]()

## Core Widget Implementations

### Text and Multi-line Input
`TextInput` and `TextArea` handle text entry. They both support `maxChars` and integration with Streamlit Forms.
- **Auto-expand:** `TextArea` uses layout adjustment hooks to dynamically adjust height based on content.
- **Form Submission:** They use enter-key handlers to trigger form submission when the user presses Enter.

### NumberInput
`NumberInput` handles both `INT` and `FLOAT` data types [frontend/lib/src/components/widgets/NumberInput/NumberInput.tsx:98-114]().
- **Formatting:** It uses a `formatValue` utility to apply Python-style format strings (e.g., `%0.2f`) to the numeric value [frontend/lib/src/components/widgets/NumberInput/NumberInput.tsx:116-126]().
- **Step Controls:** It includes increment/decrement buttons that respect the `step`, `min`, and `max` constraints defined in the Protobuf [frontend/lib/src/components/widgets/NumberInput/NumberInput.tsx:101-114]().

### Selectbox and Multiselect
These components wrap React Aria Components `ComboBox` implementations.
- **Virtualization:** They use `Virtualizer` and `ListLayout` to efficiently render thousands of options without crashing the browser [frontend/lib/src/components/widgets/Multiselect/Multiselect.tsx:33-40]().
- **Filtering:** Support for different filter modes like fuzzy, contains, and prefix filtering is managed via custom hooks [frontend/lib/src/components/widgets/Multiselect/Multiselect.tsx:62-68]().

### ChatInput
A specialized widget for conversational interfaces.
- **Multimedia Support:** It integrates file upload buttons and dropzones to allow file attachments [frontend/lib/src/components/widgets/ChatInput/ChatInput.tsx:81-85]().
- **Audio Recording:** It utilizes `useWaveformController` to handle microphone input and display real-time audio visualizations [frontend/lib/src/components/widgets/ChatInput/ChatInput.tsx:52]().

### AudioInput
The `AudioInput` widget provides a dedicated interface for microphone recording.
- **Transcoding:** It captures audio blobs and handles transcoding/uploading to the Streamlit server via the `FileUploadClient`.
- **Waveform:** Uses waveform controllers for rendering recorded audio visualizations.

## Specialized UI Logic

### Responsive Visibility
Widgets use dimension hooks to detect their rendered width. This is used to hide details like "Input Instructions" (e.g., "Press Enter to apply") on small screens to prevent UI clutter [frontend/lib/src/components/widgets/NumberInput/NumberInput.tsx:191-193]().

### Label Visibility
All widgets respect the `labelVisibility` property from the Protobuf, which can be visible, hidden, or collapsed [frontend/lib/src/components/widgets/NumberInput/NumberInput.test.tsx:221-235]().

### Query Parameter Binding
Widgets can optionally bind their state to URL query parameters via configuration bindings passed to state hooks [frontend/lib/src/components/widgets/NumberInput/NumberInput.tsx:146-152]().

## Testing and Quality Assurance

Widget components are verified through three layers of testing:

1. **Unit Tests (Vitest + React Testing Library):** Focus on component rendering, prop changes, and internal state transitions.
   - Example: Verifying `NumberInput` commits the typed value on blur [frontend/lib/src/components/widgets/NumberInput/NumberInput.test.tsx:140-164]().
2. **E2E Tests (Playwright):** Verify the full round-trip between the browser and the Python backend.
   - Example: Testing date input behavior and audio inputs [e2e_playwright/st_date_input_test.py:45-51]().
3. **Visual Regression:** Playwright snapshots ensure that UI changes (like theme updates) do not break widget layout [e2e_playwright/st_date_input_test.py:49-51]().

Sources: [frontend/lib/src/components/widgets/NumberInput/NumberInput.test.tsx:140-164](), [e2e_playwright/st_date_input_test.py:45-51]()

---

# Page: DataFrames & Data Editor

# DataFrames & Data Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-column_alignment[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-column_alignment[dark_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-column_alignment[dark_theme-firefox].png](e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-column_alignment[dark_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-column_alignment[dark_theme-webkit].png](e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-column_alignment[dark_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-column_alignment[light_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-column_alignment[light_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-column_alignment[light_theme-firefox].png](e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-column_alignment[light_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-column_alignment[light_theme-webkit].png](e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-column_alignment[light_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-hierarchical_headers[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-hierarchical_headers[dark_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-hierarchical_headers[dark_theme-firefox].png](e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-hierarchical_headers[dark_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-hierarchical_headers[dark_theme-webkit].png](e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-hierarchical_headers[dark_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-hierarchical_headers[light_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-hierarchical_headers[light_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-hierarchical_headers[light_theme-firefox].png](e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-hierarchical_headers[light_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-hierarchical_headers[light_theme-webkit].png](e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-hierarchical_headers[light_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-number_formatting[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-number_formatting[dark_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-number_formatting[dark_theme-firefox].png](e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-number_formatting[dark_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-number_formatting[dark_theme-webkit].png](e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-number_formatting[dark_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-number_formatting[light_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-number_formatting[light_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-number_formatting[light_theme-firefox].png](e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-number_formatting[light_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-number_formatting[light_theme-webkit].png](e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-number_formatting[light_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-pinned_columns[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-pinned_columns[dark_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-pinned_columns[dark_theme-firefox].png](e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-pinned_columns[dark_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-pinned_columns[dark_theme-webkit].png](e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-pinned_columns[dark_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-pinned_columns[light_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-pinned_columns[light_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-pinned_columns[light_theme-firefox].png](e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-pinned_columns[light_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-pinned_columns[light_theme-webkit].png](e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-pinned_columns[light_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_dimensions_test/st_dataframe-content-height[chromium].png](e2e_playwright/__snapshots__/linux/st_dataframe_dimensions_test/st_dataframe-content-height[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_dimensions_test/st_dataframe-content-height[webkit].png](e2e_playwright/__snapshots__/linux/st_dataframe_dimensions_test/st_dataframe-content-height[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_interactions_test/st_dataframe-column_menu[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_dataframe_interactions_test/st_dataframe-column_menu[dark_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_interactions_test/st_dataframe-column_menu[dark_theme-firefox].png](e2e_playwright/__snapshots__/linux/st_dataframe_interactions_test/st_dataframe-column_menu[dark_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_interactions_test/st_dataframe-column_menu[dark_theme-webkit].png](e2e_playwright/__snapshots__/linux/st_dataframe_interactions_test/st_dataframe-column_menu[dark_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_interactions_test/st_dataframe-column_menu[light_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_dataframe_interactions_test/st_dataframe-column_menu[light_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_interactions_test/st_dataframe-column_menu[light_theme-firefox].png](e2e_playwright/__snapshots__/linux/st_dataframe_interactions_test/st_dataframe-column_menu[light_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_interactions_test/st_dataframe-column_menu[light_theme-webkit].png](e2e_playwright/__snapshots__/linux/st_dataframe_interactions_test/st_dataframe-column_menu[light_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_selections_test/st_dataframe-programmatic_col_cell_selection[chromium].png](e2e_playwright/__snapshots__/linux/st_dataframe_selections_test/st_dataframe-programmatic_col_cell_selection[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_selections_test/st_dataframe-programmatic_col_cell_selection[firefox].png](e2e_playwright/__snapshots__/linux/st_dataframe_selections_test/st_dataframe-programmatic_col_cell_selection[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_selections_test/st_dataframe-programmatic_col_cell_selection[webkit].png](e2e_playwright/__snapshots__/linux/st_dataframe_selections_test/st_dataframe-programmatic_col_cell_selection[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_selections_test/st_dataframe-programmatic_row_selection[chromium].png](e2e_playwright/__snapshots__/linux/st_dataframe_selections_test/st_dataframe-programmatic_row_selection[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_selections_test/st_dataframe-programmatic_row_selection[firefox].png](e2e_playwright/__snapshots__/linux/st_dataframe_selections_test/st_dataframe-programmatic_row_selection[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_selections_test/st_dataframe-programmatic_row_selection[webkit].png](e2e_playwright/__snapshots__/linux/st_dataframe_selections_test/st_dataframe-programmatic_row_selection[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_selections_test/st_dataframe-single_row_required_selection[chromium].png](e2e_playwright/__snapshots__/linux/st_dataframe_selections_test/st_dataframe-single_row_required_selection[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_selections_test/st_dataframe-single_row_required_selection[firefox].png](e2e_playwright/__snapshots__/linux/st_dataframe_selections_test/st_dataframe-single_row_required_selection[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_selections_test/st_dataframe-single_row_required_selection[webkit].png](e2e_playwright/__snapshots__/linux/st_dataframe_selections_test/st_dataframe-single_row_required_selection[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_pydeck_chart_test/st_pydeck_chart-globe_view[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_pydeck_chart_test/st_pydeck_chart-globe_view[dark_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_pydeck_chart_test/st_pydeck_chart-globe_view[light_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_pydeck_chart_test/st_pydeck_chart-globe_view[light_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_pydeck_chart_test/st_pydeck_chart-orbit_point_cloud[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_pydeck_chart_test/st_pydeck_chart-orbit_point_cloud[dark_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_pydeck_chart_test/st_pydeck_chart-orbit_point_cloud[light_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_pydeck_chart_test/st_pydeck_chart-orbit_point_cloud[light_theme-chromium].png)
- [e2e_playwright/st_dataframe_config.py](e2e_playwright/st_dataframe_config.py)
- [e2e_playwright/st_dataframe_config_test.py](e2e_playwright/st_dataframe_config_test.py)
- [e2e_playwright/st_dataframe_dimensions.py](e2e_playwright/st_dataframe_dimensions.py)
- [e2e_playwright/st_dataframe_dimensions_test.py](e2e_playwright/st_dataframe_dimensions_test.py)
- [e2e_playwright/st_dataframe_interactions_test.py](e2e_playwright/st_dataframe_interactions_test.py)
- [e2e_playwright/st_dataframe_selections.py](e2e_playwright/st_dataframe_selections.py)
- [e2e_playwright/st_dataframe_selections_test.py](e2e_playwright/st_dataframe_selections_test.py)
- [e2e_playwright/st_layouts_container_various_elements_test.py](e2e_playwright/st_layouts_container_various_elements_test.py)
- [e2e_playwright/st_map.py](e2e_playwright/st_map.py)
- [e2e_playwright/st_map_test.py](e2e_playwright/st_map_test.py)
- [e2e_playwright/st_pydeck_chart.py](e2e_playwright/st_pydeck_chart.py)
- [e2e_playwright/st_pydeck_chart_test.py](e2e_playwright/st_pydeck_chart_test.py)
- [frontend/app/src/components/StatusWidget/styled-components.ts](frontend/app/src/components/StatusWidget/styled-components.ts)
- [frontend/app/src/hocs/withScreencast/components/VideoRecordedDialog/styled-components.ts](frontend/app/src/hocs/withScreencast/components/VideoRecordedDialog/styled-components.ts)
- [frontend/app/src/showDevelopmentOptions.ts](frontend/app/src/showDevelopmentOptions.ts)
- [frontend/eslint-plugin-streamlit-custom/src/enforce-memo.ts](frontend/eslint-plugin-streamlit-custom/src/enforce-memo.ts)
- [frontend/lib/src/components/ChatInput/logger.ts](frontend/lib/src/components/ChatInput/logger.ts)
- [frontend/lib/src/components/core/Layout/utils.ts](frontend/lib/src/components/core/Layout/utils.ts)
- [frontend/lib/src/components/elements/DeckGlJsonChart/DeckGlJsonChart.test.tsx](frontend/lib/src/components/elements/DeckGlJsonChart/DeckGlJsonChart.test.tsx)
- [frontend/lib/src/components/elements/DeckGlJsonChart/DeckGlJsonChart.tsx](frontend/lib/src/components/elements/DeckGlJsonChart/DeckGlJsonChart.tsx)
- [frontend/lib/src/components/elements/DeckGlJsonChart/types.ts](frontend/lib/src/components/elements/DeckGlJsonChart/types.ts)
- [frontend/lib/src/components/elements/DeckGlJsonChart/useDeckGl.test.tsx](frontend/lib/src/components/elements/DeckGlJsonChart/useDeckGl.test.tsx)
- [frontend/lib/src/components/elements/DeckGlJsonChart/useDeckGl.tsx](frontend/lib/src/components/elements/DeckGlJsonChart/useDeckGl.tsx)
- [frontend/lib/src/components/elements/DeckGlJsonChart/utils/jsonConverter.test.ts](frontend/lib/src/components/elements/DeckGlJsonChart/utils/jsonConverter.test.ts)
- [frontend/lib/src/components/elements/DeckGlJsonChart/utils/jsonConverter.ts](frontend/lib/src/components/elements/DeckGlJsonChart/utils/jsonConverter.ts)
- [frontend/lib/src/components/elements/PlotlyChart/mapboxCompat.test.ts](frontend/lib/src/components/elements/PlotlyChart/mapboxCompat.test.ts)
- [frontend/lib/src/components/elements/Table/styled-components.ts](frontend/lib/src/components/elements/Table/styled-components.ts)
- [frontend/lib/src/components/shared/CopyButton/styled-components.ts](frontend/lib/src/components/shared/CopyButton/styled-components.ts)
- [frontend/lib/src/components/widgets/AudioInput/AudioInput.test.tsx](frontend/lib/src/components/widgets/AudioInput/AudioInput.test.tsx)
- [frontend/lib/src/components/widgets/BidiComponent/hooks/useHandleHtmlAndCssContent.test.tsx](frontend/lib/src/components/widgets/BidiComponent/hooks/useHandleHtmlAndCssContent.test.tsx)
- [frontend/lib/src/components/widgets/DataFrame/DataFrame.test.tsx](frontend/lib/src/components/widgets/DataFrame/DataFrame.test.tsx)
- [frontend/lib/src/components/widgets/DataFrame/DataFrame.tsx](frontend/lib/src/components/widgets/DataFrame/DataFrame.tsx)
- [frontend/lib/src/components/widgets/DataFrame/arrowUtils.test.ts](frontend/lib/src/components/widgets/DataFrame/arrowUtils.test.ts)
- [frontend/lib/src/components/widgets/DataFrame/arrowUtils.ts](frontend/lib/src/components/widgets/DataFrame/arrowUtils.ts)
- [frontend/lib/src/components/widgets/DataFrame/columns/ChartColumn.ts](frontend/lib/src/components/widgets/DataFrame/columns/ChartColumn.ts)
- [frontend/lib/src/components/widgets/DataFrame/columns/CheckboxColumn.test.ts](frontend/lib/src/components/widgets/DataFrame/columns/CheckboxColumn.test.ts)
- [frontend/lib/src/components/widgets/DataFrame/columns/CheckboxColumn.ts](frontend/lib/src/components/widgets/DataFrame/columns/CheckboxColumn.ts)
- [frontend/lib/src/components/widgets/DataFrame/columns/DateTimeColumn.test.ts](frontend/lib/src/components/widgets/DataFrame/columns/DateTimeColumn.test.ts)
- [frontend/lib/src/components/widgets/DataFrame/columns/DateTimeColumn.ts](frontend/lib/src/components/widgets/DataFrame/columns/DateTimeColumn.ts)
- [frontend/lib/src/components/widgets/DataFrame/columns/ImageColumn.ts](frontend/lib/src/components/widgets/DataFrame/columns/ImageColumn.ts)
- [frontend/lib/src/components/widgets/DataFrame/columns/JsonColumn.ts](frontend/lib/src/components/widgets/DataFrame/columns/JsonColumn.ts)
- [frontend/lib/src/components/widgets/DataFrame/columns/LinkColumn.test.ts](frontend/lib/src/components/widgets/DataFrame/columns/LinkColumn.test.ts)
- [frontend/lib/src/components/widgets/DataFrame/columns/LinkColumn.ts](frontend/lib/src/components/widgets/DataFrame/columns/LinkColumn.ts)
- [frontend/lib/src/components/widgets/DataFrame/columns/ListColumn.ts](frontend/lib/src/components/widgets/DataFrame/columns/ListColumn.ts)
- [frontend/lib/src/components/widgets/DataFrame/columns/NumberColumn.test.ts](frontend/lib/src/components/widgets/DataFrame/columns/NumberColumn.test.ts)
- [frontend/lib/src/components/widgets/DataFrame/columns/NumberColumn.ts](frontend/lib/src/components/widgets/DataFrame/columns/NumberColumn.ts)
- [frontend/lib/src/components/widgets/DataFrame/columns/ObjectColumn.ts](frontend/lib/src/components/widgets/DataFrame/columns/ObjectColumn.ts)
- [frontend/lib/src/components/widgets/DataFrame/columns/ProgressColumn.test.ts](frontend/lib/src/components/widgets/DataFrame/columns/ProgressColumn.test.ts)
- [frontend/lib/src/components/widgets/DataFrame/columns/ProgressColumn.ts](frontend/lib/src/components/widgets/DataFrame/columns/ProgressColumn.ts)
- [frontend/lib/src/components/widgets/DataFrame/columns/SelectboxColumn.test.ts](frontend/lib/src/components/widgets/DataFrame/columns/SelectboxColumn.test.ts)
- [frontend/lib/src/components/widgets/DataFrame/columns/SelectboxColumn.ts](frontend/lib/src/components/widgets/DataFrame/columns/SelectboxColumn.ts)
- [frontend/lib/src/components/widgets/DataFrame/columns/TextColumn.test.ts](frontend/lib/src/components/widgets/DataFrame/columns/TextColumn.test.ts)
- [frontend/lib/src/components/widgets/DataFrame/columns/TextColumn.ts](frontend/lib/src/components/widgets/DataFrame/columns/TextColumn.ts)
- [frontend/lib/src/components/widgets/DataFrame/columns/cells/MultiSelectCell.test.tsx](frontend/lib/src/components/widgets/DataFrame/columns/cells/MultiSelectCell.test.tsx)
- [frontend/lib/src/components/widgets/DataFrame/columns/utils.test.ts](frontend/lib/src/components/widgets/DataFrame/columns/utils.test.ts)
- [frontend/lib/src/components/widgets/DataFrame/columns/utils.ts](frontend/lib/src/components/widgets/DataFrame/columns/utils.ts)
- [frontend/lib/src/components/widgets/DataFrame/dimensionUtils.ts](frontend/lib/src/components/widgets/DataFrame/dimensionUtils.ts)
- [frontend/lib/src/components/widgets/DataFrame/hooks/EditingState.test.ts](frontend/lib/src/components/widgets/DataFrame/hooks/EditingState.test.ts)
- [frontend/lib/src/components/widgets/DataFrame/hooks/EditingState.ts](frontend/lib/src/components/widgets/DataFrame/hooks/EditingState.ts)
- [frontend/lib/src/components/widgets/DataFrame/hooks/useColumnLoader.test.ts](frontend/lib/src/components/widgets/DataFrame/hooks/useColumnLoader.test.ts)
- [frontend/lib/src/components/widgets/DataFrame/hooks/useColumnLoader.ts](frontend/lib/src/components/widgets/DataFrame/hooks/useColumnLoader.ts)
- [frontend/lib/src/components/widgets/DataFrame/hooks/useColumnSizer.ts](frontend/lib/src/components/widgets/DataFrame/hooks/useColumnSizer.ts)
- [frontend/lib/src/components/widgets/DataFrame/hooks/useColumnSort.ts](frontend/lib/src/components/widgets/DataFrame/hooks/useColumnSort.ts)
- [frontend/lib/src/components/widgets/DataFrame/hooks/useCustomRenderer.test.ts](frontend/lib/src/components/widgets/DataFrame/hooks/useCustomRenderer.test.ts)
- [frontend/lib/src/components/widgets/DataFrame/hooks/useCustomTheme.ts](frontend/lib/src/components/widgets/DataFrame/hooks/useCustomTheme.ts)
- [frontend/lib/src/components/widgets/DataFrame/hooks/useDataEditor.test.ts](frontend/lib/src/components/widgets/DataFrame/hooks/useDataEditor.test.ts)
- [frontend/lib/src/components/widgets/DataFrame/hooks/useDataEditor.ts](frontend/lib/src/components/widgets/DataFrame/hooks/useDataEditor.ts)
- [frontend/lib/src/components/widgets/DataFrame/hooks/useDataExporter.test.ts](frontend/lib/src/components/widgets/DataFrame/hooks/useDataExporter.test.ts)
- [frontend/lib/src/components/widgets/DataFrame/hooks/useDataExporter.ts](frontend/lib/src/components/widgets/DataFrame/hooks/useDataExporter.ts)
- [frontend/lib/src/components/widgets/DataFrame/hooks/useDataLoader.test.ts](frontend/lib/src/components/widgets/DataFrame/hooks/useDataLoader.test.ts)
- [frontend/lib/src/components/widgets/DataFrame/hooks/useDataLoader.ts](frontend/lib/src/components/widgets/DataFrame/hooks/useDataLoader.ts)
- [frontend/lib/src/components/widgets/DataFrame/hooks/useSelectionHandler.test.ts](frontend/lib/src/components/widgets/DataFrame/hooks/useSelectionHandler.test.ts)
- [frontend/lib/src/components/widgets/DataFrame/hooks/useSelectionHandler.ts](frontend/lib/src/components/widgets/DataFrame/hooks/useSelectionHandler.ts)
- [frontend/lib/src/components/widgets/DataFrame/hooks/useTableSizer.test.ts](frontend/lib/src/components/widgets/DataFrame/hooks/useTableSizer.test.ts)
- [frontend/lib/src/components/widgets/DataFrame/hooks/useTableSizer.ts](frontend/lib/src/components/widgets/DataFrame/hooks/useTableSizer.ts)
- [frontend/lib/src/components/widgets/DataFrame/hooks/useWidgetState.test.ts](frontend/lib/src/components/widgets/DataFrame/hooks/useWidgetState.test.ts)
- [frontend/lib/src/components/widgets/DataFrame/hooks/useWidgetState.ts](frontend/lib/src/components/widgets/DataFrame/hooks/useWidgetState.ts)
- [frontend/lib/src/components/widgets/DataFrame/styled-components.ts](frontend/lib/src/components/widgets/DataFrame/styled-components.ts)
- [frontend/lib/src/dataframes/Quiver.test.ts](frontend/lib/src/dataframes/Quiver.test.ts)
- [frontend/lib/src/dataframes/Quiver.ts](frontend/lib/src/dataframes/Quiver.ts)
- [frontend/lib/src/dataframes/arrowFormatUtils.test.ts](frontend/lib/src/dataframes/arrowFormatUtils.test.ts)
- [frontend/lib/src/dataframes/arrowFormatUtils.ts](frontend/lib/src/dataframes/arrowFormatUtils.ts)
- [frontend/lib/src/dataframes/arrowParseUtils.ts](frontend/lib/src/dataframes/arrowParseUtils.ts)
- [frontend/lib/src/dataframes/arrowTypeUtils.test.ts](frontend/lib/src/dataframes/arrowTypeUtils.test.ts)
- [frontend/lib/src/dataframes/arrowTypeUtils.ts](frontend/lib/src/dataframes/arrowTypeUtils.ts)
- [frontend/lib/src/hooks/useDownloadUrl.ts](frontend/lib/src/hooks/useDownloadUrl.ts)
- [frontend/lib/src/util/createDownloadLinkElement.ts](frontend/lib/src/util/createDownloadLinkElement.ts)
- [lib/streamlit/components/v1/component_arrow.py](lib/streamlit/components/v1/component_arrow.py)
- [lib/streamlit/dataframe_util.py](lib/streamlit/dataframe_util.py)
- [lib/streamlit/elements/arrow.py](lib/streamlit/elements/arrow.py)
- [lib/streamlit/elements/deck_gl_json_chart.py](lib/streamlit/elements/deck_gl_json_chart.py)
- [lib/streamlit/elements/lib/built_in_chart_utils.py](lib/streamlit/elements/lib/built_in_chart_utils.py)
- [lib/streamlit/elements/lib/column_types.py](lib/streamlit/elements/lib/column_types.py)
- [lib/streamlit/elements/lib/pandas_styler_utils.py](lib/streamlit/elements/lib/pandas_styler_utils.py)
- [lib/streamlit/elements/map.py](lib/streamlit/elements/map.py)
- [lib/streamlit/elements/plotly_chart.py](lib/streamlit/elements/plotly_chart.py)
- [lib/streamlit/elements/vega_charts.py](lib/streamlit/elements/vega_charts.py)
- [lib/streamlit/elements/widgets/data_editor.py](lib/streamlit/elements/widgets/data_editor.py)
- [lib/tests/streamlit/dataframe_util_test.py](lib/tests/streamlit/dataframe_util_test.py)
- [lib/tests/streamlit/elements/arrow_dataframe_dimensions_test.py](lib/tests/streamlit/elements/arrow_dataframe_dimensions_test.py)
- [lib/tests/streamlit/elements/arrow_dataframe_test.py](lib/tests/streamlit/elements/arrow_dataframe_test.py)
- [lib/tests/streamlit/elements/data_editor_test.py](lib/tests/streamlit/elements/data_editor_test.py)
- [lib/tests/streamlit/elements/lib/column_types_test.py](lib/tests/streamlit/elements/lib/column_types_test.py)
- [lib/tests/streamlit/elements/map_test.py](lib/tests/streamlit/elements/map_test.py)
- [lib/tests/streamlit/elements/pydeck_test.py](lib/tests/streamlit/elements/pydeck_test.py)
- [lib/tests/streamlit/typing/dataframe_types.py](lib/tests/streamlit/typing/dataframe_types.py)
- [proto/streamlit/proto/Dataframe.proto](proto/streamlit/proto/Dataframe.proto)
- [proto/streamlit/proto/DeckGlJsonChart.proto](proto/streamlit/proto/DeckGlJsonChart.proto)

</details>



This page covers the technical architecture and implementation details of Streamlit's DataFrame and data editing system, centered around `st.dataframe` and `st.data_editor`. It explains Arrow/Quiver serialization, column configuration and types, selection mechanics, sorting, sizing, and the data editing reconciliation pipeline.

For broader context on widgets, see [Widget Architecture & Registration](7.1) and [Frontend Widget Components](7.2). For basic element handling, see [Element System & st.write](6.1).

## Core Implementation Split

The backend implementation for tabular data components is divided between two primary modules:

| Module | Primary Class / Function | Purpose |
|--------|--------------------------|---------|
| `lib/streamlit/elements/arrow.py` | `ArrowMixin` | Handles read-only `st.dataframe()` rendering, dataframe serialization, and selection configuration. |
| `lib/streamlit/elements/widgets/data_editor.py` | `DataEditorMixin` | Handles editable `st.data_editor()` state deserialization, row additions/deletions, and cell edit reconciliation. |

Both components share a common frontend implementation in `frontend/lib/src/components/widgets/DataFrame/DataFrame.tsx` and serialize data using Apache Arrow and protocol buffers (`streamlit.proto.Dataframe_pb2`).

Sources: [lib/streamlit/elements/arrow.py:284-337](), [lib/streamlit/elements/widgets/data_editor.py:615-679]()

## System Architecture & Data Flow

Data originates in Python as a pandas DataFrame, NumPy array, PyArrow Table, or other compatible structure. It is converted to Arrow IPC bytes via `dataframe_util.py`, marshalled into a `DataframeProto` message, transmitted across the WebSocket layer, and decoded on the React frontend using `Quiver` and `glide-data-grid`.

**Diagram: DataFrame System Architecture - Code Entity Mapping**

```mermaid
graph TB
    subgraph "PythonBackend"
        ArrowMixin["ArrowMixin.dataframe()"]
        DataEditorMixin["DataEditorMixin.data_editor()"]
        convert_pandas_df_to_arrow_bytes["dataframe_util.convert_pandas_df_to_arrow_bytes()"]
        determine_dataframe_schema["column_config_utils.determine_dataframe_schema()"]
        process_config_mapping["column_config_utils.process_config_mapping()"]
        DataEditorSerde["DataEditorSerde"]
        DataframeSelectionSerde["DataframeSelectionSerde"]
    end
    
    subgraph "ProtocolBuffers"
        DataframeProto["DataframeProto (Dataframe.proto)"]
        ArrowData["ArrowDataProto"]
    end
    
    subgraph "TypeScriptFrontend"
        DataFrameTsx["DataFrame component (DataFrame.tsx)"]
        Quiver["Quiver class (Quiver.ts)"]
        useSelectionHandler["useSelectionHandler()"]
        useDataEditor["useDataEditor()"]
        GlideDataEditor["GlideDataEditor (@glideapps/glide-data-grid)"]
    end

    ArrowMixin --> DataframeProto
    DataEditorMixin --> DataframeProto
    convert_pandas_df_to_arrow_bytes --> ArrowData
    ArrowData --> DataframeProto
    determine_dataframe_schema --> DataframeProto
    process_config_mapping --> DataframeProto
    
    DataframeProto --> DataFrameTsx
    DataFrameTsx --> Quiver
    DataFrameTsx --> useSelectionHandler
    DataFrameTsx --> useDataEditor
    DataFrameTsx --> GlideDataEditor
    
    DataEditorSerde --> DataEditorMixin
    DataframeSelectionSerde --> ArrowMixin
```

Sources: [lib/streamlit/elements/arrow.py:284-337](), [lib/streamlit/elements/widgets/data_editor.py:615-679](), [lib/streamlit/dataframe_util.py:50-100](), [frontend/lib/src/components/widgets/DataFrame/DataFrame.tsx:118-194]()

## Arrow & Quiver Serialization Pipeline

Python data structures are converted to Apache Arrow format before transmission to the browser. The `dataframe_util` module manages conversion from pandas DataFrames, Series, PyArrow tables, and other formats into IPC stream bytes.

### Conversion and Serialization Flow

```mermaid
graph LR
    subgraph "PythonConversion"
        RawInput["User Data (DataFrame, Table, etc.)"]
        convert_anything_to_pandas_df["dataframe_util.convert_anything_to_pandas_df()"]
        convert_pandas_df_to_arrow_bytes["dataframe_util.convert_pandas_df_to_arrow_bytes()"]
    end
    
    subgraph "Payload"
        ArrowBytes["Arrow IPC Bytes"]
    end
    
    subgraph "FrontendParsing"
        Quiver["Quiver.ts"]
        ArrowParseUtils["arrowParseUtils.ts"]
    end

    RawInput --> convert_anything_to_pandas_df
    convert_anything_to_pandas_df --> convert_pandas_df_to_arrow_bytes
    convert_pandas_df_to_arrow_bytes --> ArrowBytes
    ArrowBytes --> Quiver
    Quiver --> ArrowParseUtils
```

The `Quiver` TypeScript class wraps the raw Arrow IPC data on the frontend, exposing indexed accessors for rows, columns, types, and metadata.

Sources: [lib/streamlit/dataframe_util.py:50-150](), [frontend/lib/src/dataframes/Quiver.ts:1-100]()

## Column Configuration & Column Types

Streamlit provides a robust column configuration system allowing developers to customize how columns are displayed, edited, and validated.

### Column Data Kinds and Schema Determination

The backend analyzes data columns to determine their data kind (`ColumnDataKind`), which dictates available UI editors and renderers.

| ColumnDataKind | Corresponding Arrow/Pandas Types | Frontend Column Type |
|----------------|----------------------------------|----------------------|
| `INTEGER` | `int64`, `int32`, `int16`, `int8` | NumberColumn |
| `FLOAT` | `float64`, `float32` | NumberColumn |
| `STRING` | `string`, `large_string`, object | TextColumn |
| `DATETIME` | Timestamp types | DateTimeColumn |
| `BOOLEAN` | `bool` | CheckboxColumn |
| `LIST` | List types, arrays | ListColumn / TextColumn |

### Configuration Processing Flow

```mermaid
graph TB
    subgraph "PythonColumnConfig"
        column_config["column_config parameter"]
        process_config_mapping["column_config_utils.process_config_mapping()"]
        update_column_config["column_config_utils.update_column_config()"]
        apply_data_specific_configs["column_config_utils.apply_data_specific_configs()"]
        marshall_column_config["column_config_utils.marshall_column_config()"]
    end
    
    subgraph "FrontendColumns"
        toGlideColumn["columns/index.ts: toGlideColumn()"]
        BaseColumn["BaseColumn interface"]
    end

    column_config --> process_config_mapping
    process_config_mapping --> update_column_config
    update_column_config --> apply_data_specific_configs
    apply_data_specific_configs --> marshall_column_config
    marshall_column_config --> toGlideColumn
    toGlideColumn --> BaseColumn
```

Sources: [lib/streamlit/elements/lib/column_config_utils.py:46-64](), [lib/streamlit/elements/lib/column_config_utils.py:418-478](), [frontend/lib/src/components/widgets/DataFrame/columns/utils.ts:1-50]()

## Selection, Sorting, and Sizing Systems

Interactive dataframes and tables support row, column, and cell selections, client-side/server-side sorting, and dynamic sizing.

### Selection State Management

Selection modes are configured via `selection_mode` and managed by `DataframeSelectionState` and `DataframeSelectionSerde`.

```python
class DataframeSelectionState(TypedDict, total=False):
    rows: list[int]
    columns: list[str]
    cells: list[tuple[int, str]]
```

When users select items in the grid, `useSelectionHandler.ts` captures the event, synchronizes selection indices back to the backend, and triggers reruns if `on_select="rerun"` is set.

### Sorting and Sizing Architecture

- **Sorting**: Handled by hooks like `useColumnSort.ts` and `sortUtils.ts`, supporting client-side sorting across columns or server-side sort hooks.
- **Sizing**: Managed by `useColumnSizer.ts` and `useTableSizer.ts` in coordination with `re-resizable` containers.

Sources: [lib/streamlit/elements/arrow.py:88-161](), [frontend/lib/src/components/widgets/DataFrame/hooks/useSelectionHandler.ts:1-60](), [frontend/lib/src/components/widgets/DataFrame/hooks/useColumnSort.ts:1-50]()

## Data Editing & State Reconciliation

`st.data_editor` enables inline editing, adding, and deleting of rows. Edits are tracked on the frontend and reconciled on the backend.

### Editing State and Serde

The `DataEditorState` dataclass / TypedDict holds structured changes made by the user:

```python
class DataEditorState(ReadOnlyAttributeDictionary):
    edited_rows: dict[int, dict[str, Any]]
    added_rows: list[dict[str, Any]]
    deleted_rows: list[int]
```

`DataEditorSerde` handles deserializing JSON strings received from the UI widget into `DataEditorState` objects.

### Edit Reconciliation Pipeline

```mermaid
graph TB
    subgraph "FrontendEdit"
        GlideDataEditor["GlideDataEditor edits"]
        useWidgetState["useWidgetState.ts"]
        WidgetStateManager["WidgetStateManager.setElementValue()"]
    end
    
    subgraph "BackendReconciliation"
        DataEditorSerde["DataEditorSerde.deserialize()"]
        _apply_dataframe_edits["data_editor.py: _apply_dataframe_edits()"]
        _apply_cell_edits["_apply_cell_edits()"]
        _apply_row_additions["_apply_row_additions()"]
        _apply_row_deletions["_apply_row_deletions()"]
    end

    GlideDataEditor --> useWidgetState
    useWidgetState --> WidgetStateManager
    WidgetStateManager --> DataEditorSerde
    DataEditorSerde --> _apply_dataframe_edits
    _apply_dataframe_edits --> _apply_cell_edits
    _apply_dataframe_edits --> _apply_row_additions
    _apply_dataframe_edits --> _apply_row_deletions
```

Sources: [lib/streamlit/elements/widgets/data_editor.py:118-195](), [lib/streamlit/elements/widgets/data_editor.py:615-679](), [frontend/lib/src/components/widgets/DataFrame/DataFrame.tsx:100-115]()

---

# Page: Caching System

# Caching System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [e2e_playwright/st_cache_data.py](e2e_playwright/st_cache_data.py)
- [e2e_playwright/st_cache_data_test.py](e2e_playwright/st_cache_data_test.py)
- [e2e_playwright/st_cache_resource.py](e2e_playwright/st_cache_resource.py)
- [lib/streamlit/file_util.py](lib/streamlit/file_util.py)
- [lib/streamlit/git_util.py](lib/streamlit/git_util.py)
- [lib/streamlit/runtime/caching/__init__.py](lib/streamlit/runtime/caching/__init__.py)
- [lib/streamlit/runtime/caching/cache_data_api.py](lib/streamlit/runtime/caching/cache_data_api.py)
- [lib/streamlit/runtime/caching/cache_errors.py](lib/streamlit/runtime/caching/cache_errors.py)
- [lib/streamlit/runtime/caching/cache_resource_api.py](lib/streamlit/runtime/caching/cache_resource_api.py)
- [lib/streamlit/runtime/caching/cache_utils.py](lib/streamlit/runtime/caching/cache_utils.py)
- [lib/streamlit/runtime/caching/cached_message_replay.py](lib/streamlit/runtime/caching/cached_message_replay.py)
- [lib/streamlit/runtime/caching/hashing.py](lib/streamlit/runtime/caching/hashing.py)
- [lib/tests/streamlit/element_mocks.py](lib/tests/streamlit/element_mocks.py)
- [lib/tests/streamlit/file_util_test.py](lib/tests/streamlit/file_util_test.py)
- [lib/tests/streamlit/git_util_test.py](lib/tests/streamlit/git_util_test.py)
- [lib/tests/streamlit/runtime/caching/async_cache_test.py](lib/tests/streamlit/runtime/caching/async_cache_test.py)
- [lib/tests/streamlit/runtime/caching/cache_data_api_test.py](lib/tests/streamlit/runtime/caching/cache_data_api_test.py)
- [lib/tests/streamlit/runtime/caching/cache_errors_test.py](lib/tests/streamlit/runtime/caching/cache_errors_test.py)
- [lib/tests/streamlit/runtime/caching/cache_resource_api_test.py](lib/tests/streamlit/runtime/caching/cache_resource_api_test.py)
- [lib/tests/streamlit/runtime/caching/cache_utils_test.py](lib/tests/streamlit/runtime/caching/cache_utils_test.py)
- [lib/tests/streamlit/runtime/caching/common_cache_test.py](lib/tests/streamlit/runtime/caching/common_cache_test.py)
- [lib/tests/streamlit/runtime/caching/hashing_test.py](lib/tests/streamlit/runtime/caching/hashing_test.py)
- [lib/tests/streamlit/typing/cache_types.py](lib/tests/streamlit/typing/cache_types.py)
- [proto/streamlit/proto/BackMsg.proto](proto/streamlit/proto/BackMsg.proto)
- [proto/streamlit/proto/ForwardMsg.proto](proto/streamlit/proto/ForwardMsg.proto)
- [proto/streamlit/proto/GitInfo.proto](proto/streamlit/proto/GitInfo.proto)

</details>



Streamlit's caching system provides two primary decorators, `@st.cache_data` and `@st.cache_resource`, designed to optimize function execution, persist computed data, and manage long-lived resources across sessions. This document offers a high-level overview of the caching architecture. For deep technical details on cache APIs, storage backends, and error handling, see [Cache APIs & Storage](#8.1). For details on the hashing engine, custom hash functions, and large data sampling, see [Hashing Engine](#8.2).

## Architecture Overview

The caching subsystem bridges user-defined Python functions with persistent storage or in-memory caches, wrapping functions via `CachedFunc` and coordinating UI element replay through `CachedMessageReplayContext`.

Title: "CachingSystemComponentHierarchy"
```mermaid
graph TB
    subgraph "Public API [lib/streamlit/runtime/caching/__init__.py]"
        CacheDataAPI["CacheDataAPI"]
        CacheResourceAPI["CacheResourceAPI"]
    end
    
    subgraph "Core Infrastructure [lib/streamlit/runtime/caching/cache_utils.py]"
        CachedFunc["CachedFunc"]
        Cache["Cache"]
    end
    
    subgraph "Storage and Hashing [lib/streamlit/runtime/caching/]"
        DataCache["DataCache [cache_data_api.py]"]
        ResourceCache["ResourceCache [cache_resource_api.py]"]
        Hasher["_CacheFuncHasher [hashing.py]"]
    end
    
    CacheDataAPI --> CachedFunc
    CacheResourceAPI --> CachedFunc
    CachedFunc --> Cache
    Cache --> DataCache
    Cache --> ResourceCache
    CachedFunc --> Hasher
```

**Sources:** [lib/streamlit/runtime/caching/__init__.py:19-35](), [lib/streamlit/runtime/caching/cache_utils.py:112-173](), [lib/streamlit/runtime/caching/cache_data_api.py:93-160](), [lib/streamlit/runtime/caching/cache_resource_api.py:40-48]()

---

## `@st.cache_data` and `@st.cache_resource`

Streamlit splits caching into two distinct strategies depending on the nature of the cached return values:

*   **`@st.cache_data` (`CacheDataAPI`)**: Designed for data transformations, computational outputs, and database queries. It serializes return values using `pickle` so that callers always receive a safe, unmutated copy of the data [lib/streamlit/runtime/caching/cache_data_api.py:15-19](). It supports memory and local disk persistence [lib/streamlit/runtime/caching/cache_data_api.py:86]().
*   **`@st.cache_resource` (`CacheResourceAPI`)**: Designed for global singleton objects that cannot or should not be pickled, such as database connections, machine learning models, or thread pools. Objects cached with `@st.cache_resource` are shared globally across users and sessions, returning references rather than copies [lib/streamlit/runtime/caching/cache_resource_api.py:16-17]().

For detailed coverage of decorator parameters, TTL handling, cleanup callbacks, storage backends, and cached message replay, see [Cache APIs & Storage](#8.1).

**Sources:** [lib/streamlit/runtime/caching/cache_data_api.py:15-19](), [lib/streamlit/runtime/caching/cache_resource_api.py:16-17]()

---

## Hashing Engine

To determine whether a cached function call can be served from the cache, Streamlit computes unique keys for both the function itself and its input arguments using `_CacheFuncHasher` and `update_hash()` [lib/streamlit/runtime/caching/hashing.py:154-170]().

*   **Function Key**: Generated from the module name, function name, and source code [lib/streamlit/runtime/caching/cache_utils.py:483-522]().
*   **Value Key**: Generated by hashing arguments, automatically excluding arguments prefixed with a leading underscore [lib/streamlit/runtime/caching/cache_utils.py:416-481]().
*   **Specialized Handling**: Large pandas DataFrames and numpy arrays are automatically sampled to maintain hashing performance [lib/streamlit/runtime/caching/hashing.py:53-59](), and circular references are safely resolved using tracking stacks [lib/streamlit/runtime/caching/hashing.py:63-67]().

For details on custom `hash_funcs`, `_CacheFuncHasher`, sampling configurations, and `runner.cacheHashSeed`, see [Hashing Engine](#8.2).

**Sources:** [lib/streamlit/runtime/caching/hashing.py:53-67](), [lib/streamlit/runtime/caching/cache_utils.py:416-522]()

---

## Thread Safety and Cache Management

To prevent cache stampedes and race conditions when multiple sessions or threads compute values concurrently, the caching infrastructure employs synchronization primitives:

*   **Value-level Locks**: `Cache.compute_value_lock(value_key)` ensures that identical concurrent cache misses result in only a single execution [lib/streamlit/runtime/caching/cache_utils.py:148-156]().
*   **Registry Locks**: `DataCaches` and `ResourceCaches` protect internal function-cache mappings using `_caches_lock` [lib/streamlit/runtime/caching/cache_data_api.py:169](), [lib/streamlit/runtime/caching/cache_resource_api.py:128]().
*   **Clearing and Invalidation**: Caches can be cleared globally (`st.cache_data.clear()`, `st.cache_resource.clear()`) or function-wide via the `.clear()` attribute attached to decorated functions [lib/streamlit/runtime/caching/cache_utils.py:366-414]().

**Sources:** [lib/streamlit/runtime/caching/cache_utils.py:148-156](), [lib/streamlit/runtime/caching/cache_data_api.py:169](), [lib/streamlit/runtime/caching/cache_resource_api.py:128]()

---

# Page: Cache APIs & Storage

# Cache APIs & Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/st_cache_data.py](e2e_playwright/st_cache_data.py)
- [e2e_playwright/st_cache_data_test.py](e2e_playwright/st_cache_data_test.py)
- [e2e_playwright/st_cache_resource.py](e2e_playwright/st_cache_resource.py)
- [lib/streamlit/file_util.py](lib/streamlit/file_util.py)
- [lib/streamlit/runtime/caching/__init__.py](lib/streamlit/runtime/caching/__init__.py)
- [lib/streamlit/runtime/caching/cache_data_api.py](lib/streamlit/runtime/caching/cache_data_api.py)
- [lib/streamlit/runtime/caching/cache_errors.py](lib/streamlit/runtime/caching/cache_errors.py)
- [lib/streamlit/runtime/caching/cache_resource_api.py](lib/streamlit/runtime/caching/cache_resource_api.py)
- [lib/streamlit/runtime/caching/cache_utils.py](lib/streamlit/runtime/caching/cache_utils.py)
- [lib/streamlit/runtime/caching/cached_message_replay.py](lib/streamlit/runtime/caching/cached_message_replay.py)
- [lib/tests/streamlit/element_mocks.py](lib/tests/streamlit/element_mocks.py)
- [lib/tests/streamlit/file_util_test.py](lib/tests/streamlit/file_util_test.py)
- [lib/tests/streamlit/runtime/caching/async_cache_test.py](lib/tests/streamlit/runtime/caching/async_cache_test.py)
- [lib/tests/streamlit/runtime/caching/cache_data_api_test.py](lib/tests/streamlit/runtime/caching/cache_data_api_test.py)
- [lib/tests/streamlit/runtime/caching/cache_errors_test.py](lib/tests/streamlit/runtime/caching/cache_errors_test.py)
- [lib/tests/streamlit/runtime/caching/cache_resource_api_test.py](lib/tests/streamlit/runtime/caching/cache_resource_api_test.py)
- [lib/tests/streamlit/runtime/caching/cache_utils_test.py](lib/tests/streamlit/runtime/caching/cache_utils_test.py)
- [lib/tests/streamlit/runtime/caching/common_cache_test.py](lib/tests/streamlit/runtime/caching/common_cache_test.py)
- [lib/tests/streamlit/typing/cache_types.py](lib/tests/streamlit/typing/cache_types.py)

</details>



## Purpose & Scope
This section details the internal architecture of Streamlit's caching subsystem, which powers `@st.cache_data` and `@st.cache_resource`. It covers the core decorator APIs, execution wrappers in `cache_utils.py`, cached message replay mechanics for rendering side effects within cached blocks, pluggable storage backends, and specialized caching error classes.

Sources: `lib/streamlit/runtime/caching/cache_utils.py:15-75()`, `lib/streamlit/runtime/caching/cache_resource_api.py:16-52()`, `lib/streamlit/runtime/caching/cache_data_api.py:15-68()`

---

## 1. Cache Decorator Architecture (`cache_data` & `cache_resource`)

Streamlit provides two primary caching decorators exposed on the `Streamlit` namespace:
- `@st.cache_data` [lib/streamlit/runtime/caching/cache_data_api.py:15-16](): Designed for memoizing data (computations, dataframes, models) by serializing return values using `pickle` [lib/streamlit/runtime/caching/cache_errors.py:136-138]() or returning defensive copies.
- `@st.cache_resource` [lib/streamlit/runtime/caching/cache_resource_api.py:16-16](): Designed for caching global or session-scoped global singletons (database connections, machine learning models, file handles) that cannot or should not be pickled.

Both APIs inherit from common infrastructure defined in `cache_utils.py` [lib/streamlit/runtime/caching/cache_utils.py:15-15]() and use specialized manager classes (`DataCaches` and `ResourceCaches`) to handle scopes (`"global"` vs `"session"`) and TTL/max-entry eviction policies.

### Diagram: Natural Language to Code Entity Mapping for Cache APIs
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["Data Caching Decorator"]
        B["Resource Caching Decorator"]
        C["Cache Registry & Eviction"]
        D["Storage Manager"]
    end

    subgraph CodeSpace["Code Entity Space"]
        E["cache_data"]:::code
        F["cache_resource"]:::code
        G["DataCaches & ResourceCaches"]:::code
        H["CacheStorageManager"]:::code
    end

    A --> E
    B --> F
    C --> G
    D --> H

    classDef code font-family:monospace;
```
Sources: `lib/streamlit/runtime/caching/cache_data_api.py:96-164()`, `lib/streamlit/runtime/caching/cache_resource_api.py:124-193()`, `lib/streamlit/runtime/caching/__init__.py:98-99()`

---

## 2. Execution Flow & `cache_utils`

When a decorated function is invoked, the wrapper created by `make_cached_func_wrapper` [lib/streamlit/runtime/caching/cache_utils.py:50-50]() intercepts the call. It hashes input arguments via the hashing engine, computes a cache key, checks storage/memory for a hit, and executes the function on a miss.

### Refresh Modes and TTLs
Cache entries support two `RefreshMode` options [lib/streamlit/runtime/caching/cache_utils.py:100-102]:
- `"foreground"`: When the freshness TTL expires, the next user request blocks while computing the new value.
- `"background"`: When an entry is past its freshness TTL, a background thread is spawned to recompute the value while serving the stale result immediately to the user.

Sources: `lib/streamlit/runtime/caching/cache_utils.py:117-201()`, `lib/streamlit/runtime/caching/cache_resource_api.py:136-193()`, `lib/streamlit/runtime/caching/cache_data_api.py:177-212()`

---

## 3. Cached Message Replay

When `st.*` display or layout commands are executed inside a cached function, Streamlit records the resulting protocol buffer messages and layout metadata. On a cache hit, rather than re-executing the function body, Streamlit replays the captured messages into the active `DeltaGenerator` tree.

### Message Replay Pipeline

```mermaid
graph TD
    subgraph Execution["Cached Function Execution"]
        A["User Calls Function"] --> B["CachedMessageReplayContext.calling_cached_function"]
        B --> C["st.* Commands Called Inside"]
        C --> D["save_element_message / save_block_message"]
        D --> E["Capture ElementMsgData / BlockMsgData"]
    end

    subgraph Retrieval["Cache Hit & Replay"]
        F["Cache Hit Detected"] --> G["replay_cached_messages"]
        G --> H["Replay Protocol Buffers into DeltaGenerator"]
    end

    E --> G

    classDef code font-family:monospace;
```
Sources: `lib/streamlit/runtime/caching/cached_message_replay.py:49-141()`, `lib/streamlit/runtime/caching/__init__.py:44-95()`

---

## 4. Storage Backends

`@st.cache_data` interacts with pluggable storage backends through the `CacheStorage` protocol [lib/streamlit/runtime/caching/storage/cache_storage_protocol.py](), managed by `CacheStorageManager` [lib/streamlit/runtime/caching/storage/__init__.py]().

- **Memory Cache Storage**: Implemented via `MemoryCacheStorageManager`, storing pickled or raw items in-memory with LRU/TTL policies.
- **Local Disk Cache Storage**: Implemented via `LocalDiskCacheStorageManager`, persisting serialized data blocks to the local filesystem under Streamlit's cache directory.

Sources: `lib/streamlit/runtime/caching/cache_data_api.py:56-68()`, `lib/streamlit/runtime/caching/storage/dummy_cache_storage.py()`, `lib/streamlit/runtime/caching/storage/local_disk_cache_storage.py()`

---

## 5. Cache Errors & Exceptions

The caching system defines explicit exceptions in `cache_errors.py` [lib/streamlit/runtime/caching/cache_errors.py:1-25]() to guide users toward correct caching patterns:

| Exception Class | Trigger Condition |
| :--- | :--- |
| `UnhashableParamError` | An input argument cannot be hashed by the hashing engine (fixed by prefixing with `_`) [lib/streamlit/runtime/caching/cache_errors.py:52-91()]. |
| `UnserializableReturnValueError` | `@st.cache_data` encounters a return value that cannot be pickled [lib/streamlit/runtime/caching/cache_errors.py:130-144()]. |
| `CacheReplayClosureError` | A Streamlit element inside a cached function is called on an external layout block [lib/streamlit/runtime/caching/cache_errors.py:101-125()]. |
| `CachedFunctionReturnedAwaitableError` | A synchronous cached function returns an unawaited coroutine or awaitable object [lib/streamlit/runtime/caching/cache_errors.py:146-166()]. |

Sources: `lib/streamlit/runtime/caching/cache_errors.py:48-186()`, `lib/tests/streamlit/runtime/caching/cache_errors_test.py:60-146()`

---

# Page: Hashing Engine

# Hashing Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [e2e_playwright/st_cache_data.py](e2e_playwright/st_cache_data.py)
- [e2e_playwright/st_cache_data_test.py](e2e_playwright/st_cache_data_test.py)
- [e2e_playwright/st_cache_resource.py](e2e_playwright/st_cache_resource.py)
- [lib/streamlit/file_util.py](lib/streamlit/file_util.py)
- [lib/streamlit/git_util.py](lib/streamlit/git_util.py)
- [lib/streamlit/runtime/caching/__init__.py](lib/streamlit/runtime/caching/__init__.py)
- [lib/streamlit/runtime/caching/cache_data_api.py](lib/streamlit/runtime/caching/cache_data_api.py)
- [lib/streamlit/runtime/caching/cache_errors.py](lib/streamlit/runtime/caching/cache_errors.py)
- [lib/streamlit/runtime/caching/cache_resource_api.py](lib/streamlit/runtime/caching/cache_resource_api.py)
- [lib/streamlit/runtime/caching/cache_utils.py](lib/streamlit/runtime/caching/cache_utils.py)
- [lib/streamlit/runtime/caching/cached_message_replay.py](lib/streamlit/runtime/caching/cached_message_replay.py)
- [lib/streamlit/runtime/caching/hashing.py](lib/streamlit/runtime/caching/hashing.py)
- [lib/tests/streamlit/element_mocks.py](lib/tests/streamlit/element_mocks.py)
- [lib/tests/streamlit/file_util_test.py](lib/tests/streamlit/file_util_test.py)
- [lib/tests/streamlit/git_util_test.py](lib/tests/streamlit/git_util_test.py)
- [lib/tests/streamlit/runtime/caching/async_cache_test.py](lib/tests/streamlit/runtime/caching/async_cache_test.py)
- [lib/tests/streamlit/runtime/caching/cache_data_api_test.py](lib/tests/streamlit/runtime/caching/cache_data_api_test.py)
- [lib/tests/streamlit/runtime/caching/cache_errors_test.py](lib/tests/streamlit/runtime/caching/cache_errors_test.py)
- [lib/tests/streamlit/runtime/caching/cache_resource_api_test.py](lib/tests/streamlit/runtime/caching/cache_resource_api_test.py)
- [lib/tests/streamlit/runtime/caching/cache_utils_test.py](lib/tests/streamlit/runtime/caching/cache_utils_test.py)
- [lib/tests/streamlit/runtime/caching/common_cache_test.py](lib/tests/streamlit/runtime/caching/common_cache_test.py)
- [lib/tests/streamlit/runtime/caching/hashing_test.py](lib/tests/streamlit/runtime/caching/hashing_test.py)
- [lib/tests/streamlit/typing/cache_types.py](lib/tests/streamlit/typing/cache_types.py)
- [proto/streamlit/proto/BackMsg.proto](proto/streamlit/proto/BackMsg.proto)
- [proto/streamlit/proto/ForwardMsg.proto](proto/streamlit/proto/ForwardMsg.proto)
- [proto/streamlit/proto/GitInfo.proto](proto/streamlit/proto/GitInfo.proto)

</details>



## Purpose and Scope

The hashing engine is the core mechanism behind Streamlit's caching infrastructure (`@st.cache_data` and `@st.cache_resource`). It is responsible for converting arbitrary Python objects (function arguments, complex data structures, dataframes, numpy arrays, custom user classes) into stable, deterministic cryptographic or non-cryptographic hashes. These hashes form the unique keys used to look up cached computations, manage cache invalidation, and avoid redundant work across script runs.

This document covers the internal implementation of `_CacheFuncHasher`, custom `hash_funcs` injection, sampling strategies for large dataframes and numpy arrays, deterministic seed handling via `runner.cacheHashSeed`, circular reference management, and error handling.

---

## Core Hashing Architecture & `_CacheFuncHasher`

Streamlit implements a specialized hasher subclassing or wrapping standard hashing protocols to traverse Python objects safely. The primary entry point for hashing is `update_hash()` [lib/streamlit/runtime/caching/hashing.py:75-78] and `_CacheFuncHasher` [lib/streamlit/runtime/caching/hashing.py:54], which inspects object types, applies custom `hash_funcs` overrides if specified, or falls back to built-in type serializers.

When a cached function is invoked, its arguments are passed through `update_hash()`, which updates an incremental hash object (typically an MD5 hash initialized with `usedforsecurity=False` [lib/tests/streamlit/runtime/caching/hashing_test.py:74]).

```mermaid
graph TD
    A["FunctionArgument"] --> B["update_hash"]
    B --> C{"Custom hash_funcs match?"}
    C -- Yes --> D["Invoke Custom Hash Function"]
    C -- No --> E{"Check Object Type"}
    E --> F["Primitive/Bytes/String"]
    E --> G["Container (List/Dict/Set)"]
    E --> H["Large DataFrame / NumPy Array"]
    H --> I["Sample Sub-elements"]
    F --> J["Update Hasher State"]
    G --> J
    I --> J
    D --> J
    J --> K["Final MD5 Digest"]

    sub-graph "Code Entity Space"
        B["lib/streamlit/runtime/caching/hashing.py:update_hash"]
        D["lib/streamlit/runtime/caching/hashing.py:HashFuncsDict"]
        E["lib/streamlit/runtime/caching/hashing.py:_CacheFuncHasher"]
    end
```

### Sources
- `lib/streamlit/runtime/caching/hashing.py:15-131`
- `lib/tests/streamlit/runtime/caching/hashing_test.py:73-79`

---

## Custom Type Overrides (`hash_funcs`)

Users can supply custom hashing logic for unhashable or complex types via the `hash_funcs` parameter [lib/streamlit/runtime/caching/cache_data_api.py:111]. The `HashFuncsDict` type alias defines mappings from types or type names to callable hashing functions [lib/streamlit/runtime/caching/hashing.py:131]:

```python
HashFuncsDict: TypeAlias = dict[str | type[Any], Callable[[Any], Any]]
```

During traversal, if an object matches a key in `hash_funcs`, Streamlit invokes the user-provided hash function instead of its default traversal [lib/streamlit/runtime/caching/hashing.py:131]. If the user-defined hash function throws an exception, Streamlit catches it and raises a `UserHashError` [lib/streamlit/runtime/caching/hashing.py:140], which formats a stack trace detailing the hash chain and guiding the developer toward fixing the custom hash function.

### Sources
- `lib/streamlit/runtime/caching/cache_data_api.py:103-114`
- `lib/streamlit/runtime/caching/hashing.py:131-185`

---

## Large Data Sampling Mechanics & `runner.cacheHashSeed`

Hashing entire large pandas DataFrames or NumPy arrays on every function call would introduce severe performance bottlenecks. To prevent this, Streamlit automatically samples large objects when they exceed predefined thresholds.

### Sampling Thresholds
* **Pandas DataFrames / Series**: If a dataframe has more than `_PANDAS_ROWS_LARGE` (50,000) rows, Streamlit hashes a deterministic sample of size `_PANDAS_SAMPLE_SIZE` (10,000) [lib/streamlit/runtime/caching/hashing.py:52-54].
* **NumPy Arrays**: If an array size exceeds `_NP_SIZE_LARGE` (500,000) elements, it samples `_NP_SAMPLE_SIZE` (100,000) elements [lib/streamlit/runtime/caching/hashing.py:57-58].

### Deterministic Seeding (`runner.cacheHashSeed`)
To ensure that sampling remains stable across processes and runs while allowing debugging of potential hash collisions, Streamlit reads the `runner.cacheHashSeed` configuration option via `_sample_seed()` [lib/streamlit/runtime/caching/hashing.py:88-128].

```mermaid
graph TD
    A["LargeObjectReceived"] --> B{"Row / Element Count > Threshold?"}
    B -- No --> C["Hash Entire Object"]
    B -- Yes --> D["Call _sample_seed"]
    D --> E["Read config: runner.cacheHashSeed"]
    E --> F{"Valid Integer in 0 to 2**32-1?"}
    F -- Yes --> G["Initialize RNG with Seed"]
    F -- No --> H["Warn Unusable Seed & Fallback to 0"]
    G --> I["Extract Sample Indices"]
    H --> I
    I --> J["Hash Sample Data Subset"]

    sub-graph "Code Entity Space"
        D["lib/streamlit/runtime/caching/hashing.py:_sample_seed"]
        E["lib/streamlit/runtime/caching/hashing.py:config.get_option"]
        H["lib/streamlit/runtime/caching/hashing.py:_warn_unusable_sample_seed"]
    end
```

The maximum allowed seed is bound by `_MAX_SAMPLE_SEED` (`2**32 - 1`), satisfying the requirements of underlying libraries like NumPy's `RandomState` and Polars [lib/streamlit/runtime/caching/hashing.py:60-63].

### Sources
- `lib/streamlit/runtime/caching/hashing.py:52-129`

---

`_CYCLE_PLACEHOLDER`

When hashing recursive or self-referencing data structures (such as circular lists or dictionaries pointing to themselves), standard hash traversals result in infinite recursion and `RecursionError`.

Streamlit handles circular references by tracking active hash stacks (`_HashStack`) and replacing cyclic references with a distinct byte placeholder [lib/streamlit/runtime/caching/hashing.py:135-137]:

```python
_CYCLE_PLACEHOLDER: Final = (
    b"streamlit-57R34ML17-hesamagicalponyflyingthroughthesky-CYCLE"
)
```

When the hasher encounters an object already present in the current ancestry tracking stack, it injects `_CYCLE_PLACEHOLDER` into the hash stream instead of descending further, cleanly breaking the cycle while preserving deterministic identification.

### Sources
- `lib/streamlit/runtime/caching/hashing.py:133-138`

---

## Error Handling and Diagnostics

When hashing fails due to unhashable types or faulty user code, the hashing engine raises structured exceptions defined in `cache_errors.py`:

* **`UnhashableParamError`**: Raised when a function argument cannot be hashed (e.g., generators, unhashable custom objects), prompting the user to add a leading underscore (`_arg`) to skip hashing [lib/streamlit/runtime/caching/cache_errors.py:52-90].
* **`UserHashError`**: Raised when a custom `hash_funcs` callable throws an exception, providing a detailed hash stack trace to isolate the failing object [lib/streamlit/runtime/caching/hashing.py:140-185].

### Sources
- `lib/streamlit/runtime/caching/cache_errors.py:48-91`
- `lib/streamlit/runtime/caching/hashing.py:140-185`

---

# Page: Error Handling & Exceptions

# Error Handling & Exceptions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/e2e_playwright.mdc](.cursor/rules/e2e_playwright.mdc)
- [.cursor/rules/python_lib.mdc](.cursor/rules/python_lib.mdc)
- [.cursor/rules/python_tests.mdc](.cursor/rules/python_tests.mdc)
- [.github/instructions/e2e_playwright.instructions.md](.github/instructions/e2e_playwright.instructions.md)
- [.github/instructions/python_lib.instructions.md](.github/instructions/python_lib.instructions.md)
- [.github/instructions/python_tests.instructions.md](.github/instructions/python_tests.instructions.md)
- [e2e_playwright/AGENTS.md](e2e_playwright/AGENTS.md)
- [e2e_playwright/__snapshots__/linux/st_dialog_test/st_dialog-with_inline_error[chromium].png](e2e_playwright/__snapshots__/linux/st_dialog_test/st_dialog-with_inline_error[chromium].png)
- [e2e_playwright/load_testing/README.md](e2e_playwright/load_testing/README.md)
- [frontend/README.md](frontend/README.md)
- [lib/streamlit/AGENTS.md](lib/streamlit/AGENTS.md)
- [lib/streamlit/deprecation_util.py](lib/streamlit/deprecation_util.py)
- [lib/streamlit/elements/exception.py](lib/streamlit/elements/exception.py)
- [lib/streamlit/elements/form.py](lib/streamlit/elements/form.py)
- [lib/streamlit/elements/lib/column_config_utils.py](lib/streamlit/elements/lib/column_config_utils.py)
- [lib/streamlit/elements/lib/policies.py](lib/streamlit/elements/lib/policies.py)
- [lib/streamlit/error_util.py](lib/streamlit/error_util.py)
- [lib/streamlit/errors.py](lib/streamlit/errors.py)
- [lib/streamlit/hello/plotting_demo.py](lib/streamlit/hello/plotting_demo.py)
- [lib/streamlit/runtime/metrics_util.py](lib/streamlit/runtime/metrics_util.py)
- [lib/streamlit/runtime/state/session_state_proxy.py](lib/streamlit/runtime/state/session_state_proxy.py)
- [lib/tests/AGENTS.md](lib/tests/AGENTS.md)
- [lib/tests/streamlit/components/lib/local_component_registry_test.py](lib/tests/streamlit/components/lib/local_component_registry_test.py)
- [lib/tests/streamlit/components/v2/test_get_bidi_component_manager.py](lib/tests/streamlit/components/v2/test_get_bidi_component_manager.py)
- [lib/tests/streamlit/dataframe/lazy_df_adapters_test.py](lib/tests/streamlit/dataframe/lazy_df_adapters_test.py)
- [lib/tests/streamlit/dataframe/lazy_df_source_test.py](lib/tests/streamlit/dataframe/lazy_df_source_test.py)
- [lib/tests/streamlit/deprecation_util_test.py](lib/tests/streamlit/deprecation_util_test.py)
- [lib/tests/streamlit/elements/element_policies_test.py](lib/tests/streamlit/elements/element_policies_test.py)
- [lib/tests/streamlit/elements/exception_test.py](lib/tests/streamlit/elements/exception_test.py)
- [lib/tests/streamlit/elements/json_test.py](lib/tests/streamlit/elements/json_test.py)
- [lib/tests/streamlit/elements/lib/column_config_utils_test.py](lib/tests/streamlit/elements/lib/column_config_utils_test.py)
- [lib/tests/streamlit/elements/lib/skeleton_placeholder_test.py](lib/tests/streamlit/elements/lib/skeleton_placeholder_test.py)
- [lib/tests/streamlit/elements/lib/subtitle_utils_test.py](lib/tests/streamlit/elements/lib/subtitle_utils_test.py)
- [lib/tests/streamlit/error_util_test.py](lib/tests/streamlit/error_util_test.py)
- [lib/tests/streamlit/errors_test.py](lib/tests/streamlit/errors_test.py)
- [lib/tests/streamlit/form_test.py](lib/tests/streamlit/form_test.py)
- [lib/tests/streamlit/platform_test.py](lib/tests/streamlit/platform_test.py)
- [lib/tests/streamlit/runtime/caching/cache_type_test.py](lib/tests/streamlit/runtime/caching/cache_type_test.py)
- [lib/tests/streamlit/runtime/dataframe_source_manager_test.py](lib/tests/streamlit/runtime/dataframe_source_manager_test.py)
- [lib/tests/streamlit/runtime/metrics_util_test.py](lib/tests/streamlit/runtime/metrics_util_test.py)
- [lib/tests/streamlit/runtime/parallel_fragment_coordinator_test.py](lib/tests/streamlit/runtime/parallel_fragment_coordinator_test.py)
- [lib/tests/streamlit/runtime/scriptrunner/magic_funcs_test.py](lib/tests/streamlit/runtime/scriptrunner/magic_funcs_test.py)
- [lib/tests/streamlit/runtime/uploaded_file_manager_test.py](lib/tests/streamlit/runtime/uploaded_file_manager_test.py)
- [lib/tests/streamlit/typing/README.md](lib/tests/streamlit/typing/README.md)
- [lib/tests/streamlit/typing/feedback_types.py](lib/tests/streamlit/typing/feedback_types.py)

</details>



## Purpose and Scope

This page documents Streamlit's error handling and exception system, including the exception class hierarchy, how exceptions are displayed to users, stack trace filtering, `error_util`, and configuration-based error disclosure. For information about validation errors in specific UI components, see [Widget System](#7) and [Layout System](#6.3). For script execution errors and control flow, see [Script Execution & Runtime](#3.3).

## Exception Hierarchy

Streamlit defines a structured exception hierarchy rooted in the `Error` base class (`lib/streamlit/errors.py`). All Streamlit-specific exceptions inherit from this base, allowing callers to catch Streamlit errors specifically.

### Base Exception Classes

```mermaid
graph TD
    BaseException["BaseException<br/>(Python built-in)"]
    Error["Error<br/>lib/streamlit/errors.py"]
    Warning["Warning<br/>(Python built-in)"]
    
    BaseException --> Error
    BaseException --> Warning
    
    Error --> MarkdownFormattedException["MarkdownFormattedException<br/>messages support markdown"]
    Error --> StreamlitComponentRegistryError["StreamlitComponentRegistryError"]
    Error --> FragmentStorageKeyError["FragmentStorageKeyError"]
    Error --> FragmentHandledException["FragmentHandledException"]
    Error --> NoSessionContext["NoSessionContext"]
    Error --> StreamlitMaxRetriesError["StreamlitMaxRetriesError"]
    
    MarkdownFormattedException --> StreamlitAPIException["StreamlitAPIException<br/>user-facing API errors<br/>filtered stack traces"]
    
    StreamlitAPIException --> DuplicateWidgetID["DuplicateWidgetID"]
    StreamlitAPIException --> StreamlitAuthError["StreamlitAuthError"]
    StreamlitAPIException --> UnserializableSessionStateError["UnserializableSessionStateError"]
    StreamlitAPIException --> LocalizableStreamlitException["LocalizableStreamlitException"]
    
    StreamlitAPIException -.-> Warning
    StreamlitAPIException --> StreamlitAPIWarning["StreamlitAPIWarning<br/>displayed not raised"]
    
    DuplicateWidgetID --> StreamlitDuplicateElementId["StreamlitDuplicateElementId"]
    DuplicateWidgetID --> StreamlitDuplicateElementKey["StreamlitDuplicateElementKey"]
```

**Sources:** [lib/streamlit/errors.py:30-168]()

### Error Base Class

The `Error` class at [lib/streamlit/errors.py:30-36]() serves as the base for all Streamlit exceptions. It is used for both user-facing errors (via `StreamlitAPIException`) and internal Streamlit errors.

### StreamlitAPIException

`StreamlitAPIException` at [lib/streamlit/errors.py:76-103]() is the base for all exceptions raised due to incorrect usage of the Streamlit API. Key characteristics:

| Property | Description |
|----------|-------------|
| Base Class | `MarkdownFormattedException` |
| Purpose | User-facing API errors from malformed `st.*` calls |
| Stack Trace | Streamlit-internal frames are filtered out |
| Display | Rendered with markdown formatting support |

**Sources:** [lib/streamlit/errors.py:76-103]()

### MarkdownFormattedException

Defined at [lib/streamlit/errors.py:64-69](), this class enables exceptions to include markdown formatting in their messages, which is rendered nicely in the frontend. The exception marshalling code checks for this type to set the message options correctly.

**Sources:** [lib/streamlit/errors.py:64-69](), [lib/streamlit/elements/exception.py:156-166]()

## Specific Exception Categories

### Widget and Element Errors

Multiple widgets with the same generated key or user-specified key report errors to prevent state collisions.

| Exception | Purpose | Defined At |
|-----------|---------|------------|
| `DuplicateWidgetID` | Base for widget ID conflicts | [lib/streamlit/errors.py:108-110]() |
| `StreamlitDuplicateElementId` | Auto-generated element ID collision | [lib/streamlit/errors.py:128-142]() |
| `StreamlitDuplicateElementKey` | User-provided key collision | [lib/streamlit/errors.py:144-155]() |
| `UnserializableSessionStateError` | Illegal session_state assignment | [lib/streamlit/errors.py:157-161]() |

**Sources:** [lib/streamlit/errors.py:108-161]()

## Exception Display System

When an exception occurs, Streamlit marshals it into a protobuf message (`ExceptionProto`) and sends it to the frontend for display.

### Exception Display Flow

```mermaid
graph TB
    UserScript["User Script<br/>raises exception"]
    ScriptRunner["ScriptRunner<br/>catches exception"]
    handle_uncaught["handle_user_script_exception()<br/>lib/streamlit/error_util.py:187"]
    
    UserScript --> ScriptRunner
    ScriptRunner --> handle_uncaught
    
    subgraph "Error Logging"
        enableRich{"config:<br/>logger.enableRich?"}
        print_rich["_print_rich_exception()<br/>lib/streamlit/error_util.py:31"]
        log_error["_LOGGER.error()<br/>standard logging"]
        
        handle_uncaught --> enableRich
        enableRich -->|true| print_rich
        enableRich -->|false| log_error
    end
    
    subgraph "Frontend Display"
        show_exception["show_uncaught_app_exception()<br/>lib/streamlit/error_util.py:82"]
        exception_func["_exception()<br/>lib/streamlit/elements/exception.py:112"]
        marshall["marshall()<br/>lib/streamlit/elements/exception.py:128"]
        proto["ExceptionProto<br/>streamlit.proto.Exception_pb2"]
        
        handle_uncaught --> show_exception
        show_exception --> exception_func
        exception_func --> marshall
        marshall --> proto
    end
    
    proto --> Frontend["Frontend<br/>AppRoot displays exception"]
```

**Sources:** [lib/streamlit/error_util.py:82-132](), [lib/streamlit/elements/exception.py:112-179]()

### Exception Marshalling and Stack Trace Filtering

The `marshall()` function at [lib/streamlit/elements/exception.py:128-179]() converts a Python exception into an `ExceptionProto` message, while `_get_stack_trace_str_list()` extracts and cleans trace summaries.

```mermaid
graph TD
    exception["BaseException object"]
    marshall["marshall()<br/>lib/streamlit/elements/exception.py:128"]
    
    marshall --> extract_type["Extract exception type"]
    marshall --> extract_trace["_get_stack_trace_str_list()"]
    marshall --> extract_message["Extract message"]
    
    subgraph "Stack Trace Processing"
        extract_trace --> split["_split_internal_streamlit_frames()"]
        split --> internal["Internal Streamlit frames filtered"]
        split --> external["User script frames retained"]
    end
```

**Sources:** [lib/streamlit/elements/exception.py:128-179]()

## Configuration-Based Error Disclosure

For production deployments, Streamlit can redact error details to prevent data leaks. This is controlled by the `client.showErrorDetails` configuration option.

| Config Value | Message | Stack Trace | Type | Description |
|--------------|---------|-------------|------|-------------|
| `true` / `"full"` | ✓ | ✓ | ✓ | Show all error details |
| `false` / `"stacktrace"` | ✗ | ✓ | ✓ | Show type and trace, hide message |
| `"type"` | ✗ | ✗ | ✓ | Show only exception type |
| Other | ✗ | ✗ | ✗ | Show generic error message |

**Sources:** [lib/streamlit/elements/exception.py:50-63]()

## Rich Exception Printing

When `logger.enableRich` is enabled, Streamlit uses the Rich library for enhanced exception formatting in the console via `_print_rich_exception()` [lib/streamlit/error_util.py:31-79](). It configures a custom panel style and suppresses Streamlit internal traces to keep output focused on user code.

**Sources:** [lib/streamlit/error_util.py:31-79]()

Sources:
- [lib/streamlit/errors.py]()
- [lib/streamlit/elements/exception.py]()
- [lib/streamlit/error_util.py]()

---

# Page: File Handling & Uploads

# File Handling & Uploads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/st_file_uploader.py](e2e_playwright/st_file_uploader.py)
- [e2e_playwright/st_file_uploader_test.py](e2e_playwright/st_file_uploader_test.py)
- [frontend/lib/src/components/shared/ElementFullscreen/useFullscreen.test.tsx](frontend/lib/src/components/shared/ElementFullscreen/useFullscreen.test.tsx)
- [frontend/lib/src/components/widgets/ChatInput/fileUpload/createDropHandler.test.ts](frontend/lib/src/components/widgets/ChatInput/fileUpload/createDropHandler.test.ts)
- [frontend/lib/src/components/widgets/ChatInput/fileUpload/createDropHandler.ts](frontend/lib/src/components/widgets/ChatInput/fileUpload/createDropHandler.ts)
- [frontend/lib/src/components/widgets/ChatInput/fileUpload/fileUploadUtils.test.ts](frontend/lib/src/components/widgets/ChatInput/fileUpload/fileUploadUtils.test.ts)
- [frontend/lib/src/components/widgets/ChatInput/fileUpload/fileUploadUtils.ts](frontend/lib/src/components/widgets/ChatInput/fileUpload/fileUploadUtils.ts)
- [frontend/lib/src/components/widgets/DataFrame/columns/cells/JsonCell.test.tsx](frontend/lib/src/components/widgets/DataFrame/columns/cells/JsonCell.test.tsx)
- [frontend/lib/src/components/widgets/DataFrame/columns/cells/MediaCell.test.tsx](frontend/lib/src/components/widgets/DataFrame/columns/cells/MediaCell.test.tsx)
- [frontend/lib/src/components/widgets/Feedback/Feedback.test.tsx](frontend/lib/src/components/widgets/Feedback/Feedback.test.tsx)
- [frontend/lib/src/components/widgets/Feedback/Feedback.tsx](frontend/lib/src/components/widgets/Feedback/Feedback.tsx)
- [frontend/lib/src/components/widgets/FileUploader/FileDropzone.test.tsx](frontend/lib/src/components/widgets/FileUploader/FileDropzone.test.tsx)
- [frontend/lib/src/components/widgets/FileUploader/FileDropzone.tsx](frontend/lib/src/components/widgets/FileUploader/FileDropzone.tsx)
- [frontend/lib/src/components/widgets/FileUploader/FileUploader.test.tsx](frontend/lib/src/components/widgets/FileUploader/FileUploader.test.tsx)
- [frontend/lib/src/components/widgets/FileUploader/FileUploader.tsx](frontend/lib/src/components/widgets/FileUploader/FileUploader.tsx)
- [frontend/lib/src/components/widgets/FileUploader/styled-components.ts](frontend/lib/src/components/widgets/FileUploader/styled-components.ts)
- [frontend/lib/src/components/widgets/FileUploader/utils.test.ts](frontend/lib/src/components/widgets/FileUploader/utils.test.ts)
- [frontend/lib/src/components/widgets/FileUploader/utils.ts](frontend/lib/src/components/widgets/FileUploader/utils.ts)
- [frontend/lib/src/util/FileHelper.test.ts](frontend/lib/src/util/FileHelper.test.ts)
- [frontend/lib/src/util/FileHelper.ts](frontend/lib/src/util/FileHelper.ts)
- [lib/streamlit/commands/logo.py](lib/streamlit/commands/logo.py)
- [lib/streamlit/runtime/forward_msg_cache.py](lib/streamlit/runtime/forward_msg_cache.py)
- [lib/streamlit/runtime/media_file_manager.py](lib/streamlit/runtime/media_file_manager.py)
- [lib/streamlit/runtime/memory_media_file_storage.py](lib/streamlit/runtime/memory_media_file_storage.py)
- [lib/streamlit/runtime/memory_uploaded_file_manager.py](lib/streamlit/runtime/memory_uploaded_file_manager.py)
- [lib/streamlit/runtime/uploaded_file_manager.py](lib/streamlit/runtime/uploaded_file_manager.py)
- [lib/streamlit/user_info.py](lib/streamlit/user_info.py)
- [lib/tests/delta_generator_test_case.py](lib/tests/delta_generator_test_case.py)
- [lib/tests/exception_capturing_thread.py](lib/tests/exception_capturing_thread.py)
- [lib/tests/streamlit/runtime/forward_msg_cache_test.py](lib/tests/streamlit/runtime/forward_msg_cache_test.py)
- [lib/tests/streamlit/runtime/media_file_manager_test.py](lib/tests/streamlit/runtime/media_file_manager_test.py)
- [lib/tests/streamlit/runtime/memory_media_file_storage_test.py](lib/tests/streamlit/runtime/memory_media_file_storage_test.py)
- [lib/tests/streamlit/user_info_test.py](lib/tests/streamlit/user_info_test.py)
- [lib/tests/testutil.py](lib/tests/testutil.py)

</details>



## Purpose and Scope

This document covers Streamlit's file handling infrastructure, including the `FileUploader` widget, `CameraInput`, and `ChatInput` file management, as well as media file handling and temporary file cleanup. It details how users upload files, how these files are stored in the backend via managers, and how they are made available to user scripts through the `UploadedFile` interface.

For session state management, see [Session & State Management](). For general widget architecture, see [Widget System]().

---

## File Upload Architecture Overview

Streamlit's file handling system coordinates frontend UI components, a dedicated upload client, and backend managers that handle the lifecycle of uploaded data.

### System Data Flow

The following diagram bridges the "Natural Language Space" of user actions to the "Code Entity Space" of classes and methods in the codebase.

**Diagram: File Upload Data Flow**
```mermaid
graph TB
    subgraph "Frontend (React Space)"
        UI["FileUploader.tsx"]
        FUC["FileUploadClient.ts"]
        UFI["UploadFileInfo.ts"]
    end
    
    subgraph "Communication (HTTP/WS)"
        POST["POST /upload_file"]
        BMSG["BackMsg (FileUploaderState)"]
    end
    
    subgraph "Backend (Python Space)"
        UFM["UploadedFileManager (streamlit/runtime/uploaded_file_manager.py)"]
        UFH["UploadFileHandler (streamlit/web/server/upload_file_request_handler.py)"]
        SS["AppSession"]
    end

    UI -->|"triggers upload"| FUC
    FUC -->|"multipart/form-data"| POST
    POST -->|"handled by"| UFH
    UFH -->|"stores via"| UFM
    UFM -->|"returns FileURLs"| POST
    POST -->|"success callback"| UI
    UI -->|"updates status"| UFI
    UI -->|"sends state"| BMSG
    BMSG -->|"triggers rerun"| SS
    SS -->|"script access"| UFM
```
Sources: [frontend/lib/src/components/widgets/FileUploader/FileUploader.tsx:125-140](), [lib/streamlit/runtime/uploaded_file_manager.py:124-184]()

---

## File Uploader Widget

The `st.file_uploader` widget is the primary interface for user-driven file ingestion.

### Frontend Implementation
The frontend component `FileUploader.tsx` manages a list of `UploadFileInfo` objects. It integrates `react-dropzone` via `FileDropzone.tsx` to handle drag-and-drop interactions and file selection dialogs [frontend/lib/src/components/widgets/FileUploader/FileDropzone.tsx:62-71]().

Key functions in `FileUploader.tsx`:
- `createInitialFiles`: Reconstructs the file list from `WidgetStateManager` on component initialization [frontend/lib/src/components/widgets/FileUploader/FileUploader.tsx:64-95]().
- `toWidgetState`: Converts the local `UploadFileInfo` array into a `FileUploaderState` protobuf message sent back to the server [frontend/lib/src/components/widgets/FileUploader/FileUploader.tsx:101-118]().
- `setFilesImmediate`: Synchronously updates file state using `flushSync` to prevent race conditions during upload callbacks [frontend/lib/src/components/widgets/FileUploader/FileUploader.tsx:171-187]().

Sources: [frontend/lib/src/components/widgets/FileUploader/FileUploader.tsx:17-119](), [frontend/lib/src/components/widgets/FileUploader/FileDropzone.tsx:51-71]()

---

## Uploaded File Management

The backend manages uploaded files through implementations of the `UploadedFileManager` protocol. Files are indexed by a `file_id` and tied to a specific `session_id` [lib/streamlit/runtime/uploaded_file_manager.py:124-164]().

### UploadedFile Class
When a user script accesses an uploaded file, it receives an instance of `UploadedFile` (which inherits from `io.BytesIO`) [lib/streamlit/runtime/uploaded_file_manager.py:61-123]().

**Diagram: UploadedFile Class Architecture**
```mermaid
classDiagram
    class UploadedFile {
        +str file_id
        +str name
        +str type
        +int size
        +bytes getvalue()
        +int read()
    }
    class UploadedFileManager {
        <<protocol>>
        +get_files(session_id, file_ids) List[UploadedFileRec]
        +remove_session_files(session_id) None
        +get_upload_urls(session_id, file_names) List[UploadFileUrlInfo]
    }
    class UploadedFileRec {
        +str file_id
        +str name
        +str type
        +bytes data
    }
    class UploadFileUrlInfo {
        +str file_id
        +str upload_url
        +str delete_url
    }
    
    UploadedFile --> UploadedFileRec : "initialized from"
    UploadedFileManager --> UploadedFileRec : "returns records"
    UploadedFileManager --> UploadFileUrlInfo : "returns URLs"
```
Sources: [lib/streamlit/runtime/uploaded_file_manager.py:30-123]()

---

## Media File Management

Media files (images, audio, and video generated or referenced by scripts) are handled by the `MediaFileManager` [lib/tests/delta_generator_test_case.py:93-93]().

### Lifecycle & Cleanup
1. **Registration**: When media rendering commands (like `st.image` or `st.audio`) execute, content is hashed and registered with the `MediaFileManager`.
2. **Serving**: Files are exposed via managed endpoints (e.g., `MEDIA_ENDPOINT`) [lib/tests/delta_generator_test_case.py:45-45]().
3. **Session Purging**: Files unreferenced after script reruns are cleaned up to prevent memory leakage.

Sources: [lib/tests/delta_generator_test_case.py:77-96](), [lib/tests/streamlit/runtime/media_file_manager_test.py:102-120]()

---

## File Status Tracking & Protobuf Integration

The frontend tracks upload progress and states using the `UploadFileInfo` class and synchronizes via protocol buffers.

| Protobuf Entity | Purpose |
|-----------------|---------|
| `FileUploaderState` | Container for all files associated with a widget instance [frontend/lib/src/components/widgets/FileUploader/FileUploader.tsx:101-118](). |
| `UploadedFileInfo` | Metadata for a single file including `fileId`, `name`, `size`, and `fileUrls` [frontend/lib/src/components/widgets/FileUploader/FileUploader.tsx:103-115](). |
| `FileURLs` | Holds `uploadUrl` and `deleteUrl` for client-side transport operations [frontend/lib/src/components/widgets/FileUploader/FileUploader.tsx:83-88](). |

Sources: [frontend/lib/src/components/widgets/FileUploader/FileUploader.tsx:22-28]()

---

## Testing Infrastructure

File handling functionality is thoroughly tested across layers:
- **Frontend Unit Tests**: `FileUploader.test.tsx` and `FileDropzone.test.tsx` validate rendering, drop behaviors, and `FileUploadClient` mock interactions [frontend/lib/src/components/widgets/FileUploader/FileUploader.test.tsx:136-170](), [frontend/lib/src/components/widgets/FileUploader/FileDropzone.test.tsx:34-48]().
- **End-to-End Tests**: Playwright tests in `st_file_uploader_test.py` use file choosers and temporary directory payloads to verify multi-file ingestion and error conditions [e2e_playwright/st_file_uploader_test.py:40-72](), [e2e_playwright/st_file_uploader_test.py:142-176]().

Sources: [frontend/lib/src/components/widgets/FileUploader/FileUploader.test.tsx:1-170](), [e2e_playwright/st_file_uploader_test.py:40-176]()

---

# Page: Protocol Buffers & Type System

# Protocol Buffers & Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [frontend/lib/src/components/core/Block/ElementContainer.test.tsx](frontend/lib/src/components/core/Block/ElementContainer.test.tsx)
- [frontend/lib/src/components/core/Block/ElementContainer.tsx](frontend/lib/src/components/core/Block/ElementContainer.tsx)
- [frontend/lib/src/components/core/Block/ElementContainerConfig.test.ts](frontend/lib/src/components/core/Block/ElementContainerConfig.test.ts)
- [frontend/lib/src/components/core/Block/ElementContainerConfig.ts](frontend/lib/src/components/core/Block/ElementContainerConfig.ts)
- [frontend/lib/src/components/core/Block/ElementNodeRenderer.test.tsx](frontend/lib/src/components/core/Block/ElementNodeRenderer.test.tsx)
- [frontend/lib/src/components/core/Block/ElementNodeRenderer.tsx](frontend/lib/src/components/core/Block/ElementNodeRenderer.tsx)
- [frontend/lib/src/components/elements/Help/Help.test.tsx](frontend/lib/src/components/elements/Help/Help.test.tsx)
- [frontend/lib/src/components/elements/Help/Help.tsx](frontend/lib/src/components/elements/Help/Help.tsx)
- [frontend/lib/src/components/elements/Help/styled-components.ts](frontend/lib/src/components/elements/Help/styled-components.ts)
- [frontend/lib/src/components/shared/TooltipIcon/TooltipIcon.tsx](frontend/lib/src/components/shared/TooltipIcon/TooltipIcon.tsx)
- [frontend/lib/src/components/widgets/BaseWidget/WidgetLabelHelpIcon.tsx](frontend/lib/src/components/widgets/BaseWidget/WidgetLabelHelpIcon.tsx)
- [lib/streamlit/git_util.py](lib/streamlit/git_util.py)
- [lib/streamlit/runtime/caching/hashing.py](lib/streamlit/runtime/caching/hashing.py)
- [lib/tests/streamlit/git_util_test.py](lib/tests/streamlit/git_util_test.py)
- [lib/tests/streamlit/runtime/caching/hashing_test.py](lib/tests/streamlit/runtime/caching/hashing_test.py)
- [proto/streamlit/proto/ArrowData.proto](proto/streamlit/proto/ArrowData.proto)
- [proto/streamlit/proto/AuthRedirect.proto](proto/streamlit/proto/AuthRedirect.proto)
- [proto/streamlit/proto/BackMsg.proto](proto/streamlit/proto/BackMsg.proto)
- [proto/streamlit/proto/BidiComponent.proto](proto/streamlit/proto/BidiComponent.proto)
- [proto/streamlit/proto/Common.proto](proto/streamlit/proto/Common.proto)
- [proto/streamlit/proto/Element.proto](proto/streamlit/proto/Element.proto)
- [proto/streamlit/proto/ForwardMsg.proto](proto/streamlit/proto/ForwardMsg.proto)
- [proto/streamlit/proto/GitInfo.proto](proto/streamlit/proto/GitInfo.proto)
- [proto/streamlit/proto/WidgetStates.proto](proto/streamlit/proto/WidgetStates.proto)

</details>



This page provides an overview of Streamlit's protocol buffer communication layer and runtime type system. Protocol buffers define the strict binary contract for all communication between the Python backend and the React frontend, while the type system enables efficient runtime type detection and data format conversion (such as Arrow serialization) without expensive upfront library imports.

---

## Overview & Architecture

Streamlit's architecture relies on two complementary pillars to transmit data and control app execution:
1. **Protocol Buffers (`proto/`)**: Defines message serialization contracts compiled into both Python backend classes and TypeScript frontend bindings via the build system [Makefile:106-135]().
2. **Type System & Detection (`type_util.py`, `dataframe_util.py`)**: Identifies Python objects dynamically using fully qualified names (FQNs) and pattern matching, routing them to appropriate renderers or serializing them into Apache Arrow IPC format.

```mermaid
graph TB
    subgraph "Python Backend"
        PyTypes["Type System<br/>type_util.py / dataframe_util.py"]
        ProtoPy["Generated Python Protos<br/>lib/streamlit/proto/*_pb2.py"]
    end

    subgraph "Build & Schema"
        ProtoFiles["Proto Definitions<br/>proto/streamlit/proto/*.proto"]
        MakeTarget["Makefile<br/>make protobuf"]
    end

    subgraph "React Frontend"
        TSProto["Generated TS Protos<br/>@streamlit/protobuf"]
        Renderer["Element / Widget Renderers"]
    end

    subgraph "WebSocket Stream"
        ForwardMsg["ForwardMsg<br/>Backend → Frontend"]
        BackMsg["BackMsg<br/>Frontend → Backend"]
    end

    ProtoFiles -->|"protoc / pbjs"| MakeTarget
    MakeTarget --> ProtoPy
    MakeTarget --> TSProto
    
    PyTypes -->|"Produces Delta"| ForwardMsg
    ProtoPy --> ForwardMsg
    ForwardMsg -->|"/_stcore/stream"| TSProto
    TSProto --> Renderer
    
    Renderer -->|"User Action / Widget State"| BackMsg
    BackMsg -->|"State Sync"| PyTypes

    style ForwardMsg fill:#e8f4f8
    style BackMsg fill:#fff4e8
    style ProtoFiles fill:#f9f9f9
```

Sources: [Makefile:106-135](), [proto/streamlit/proto/Element.proto:80-153](), [proto/streamlit/proto/ForwardMsg.proto:37-104]()

---

## 11.1 Message Protocol (ForwardMsg / BackMsg)

The communication contract between the server and the browser is structured around two central protobuf definitions: `ForwardMsg` (server-to-client updates, component deltas, and lifecycle events) and `BackMsg` (client-to-server widget state updates, heartbeats, and script reruns). 

Core features include session initialization (`NewSession`), layout delta streams (`Delta`), widget state synchronization (`WidgetStates`), and server-side backend operations. Messages also support ref-hash caching and deduplication to minimize network payload sizes over WebSocket streams.

For deep technical details on message schemas, delta generation, widget state structures, and message caching, see [Message Protocol (ForwardMsg / BackMsg)](#11.1).

Sources: [proto/streamlit/proto/ForwardMsg.proto:37-104](), [proto/streamlit/proto/BackMsg.proto](), [proto/streamlit/proto/WidgetStates.proto:23-68]()

---

## 11.2 Type Detection & Data Formats

Streamlit evaluates diverse user data types efficiently using module and class name pattern matching in `type_util.py` rather than importing heavy libraries like Altair, Plotly, or PyTorch at startup. 

Tabular data formats (pandas, Polars, Snowpark, PyArrow) are detected via `dataframe_util.py` and standardized into Apache Arrow IPC tables before transmission to the frontend widgets like `st.dataframe` and `st.data_editor`.

For details on type detection helpers, `DataFormat` enums, Arrow conversion pipelines, and public typing test stubs, see [Type Detection & Data Formats](#11.2).

Sources: [lib/streamlit/type_util.py](), [lib/streamlit/dataframe_util.py]()

---

# Page: Message Protocol (ForwardMsg / BackMsg)

# Message Protocol (ForwardMsg / BackMsg)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[chromium].png](e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[chromium].png)
- [e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[firefox].png](e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[firefox].png)
- [e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[webkit].png](e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[webkit].png)
- [e2e_playwright/theming/custom_theme_test.py](e2e_playwright/theming/custom_theme_test.py)
- [frontend/lib/src/components/core/Block/ElementContainer.test.tsx](frontend/lib/src/components/core/Block/ElementContainer.test.tsx)
- [frontend/lib/src/components/core/Block/ElementContainer.tsx](frontend/lib/src/components/core/Block/ElementContainer.tsx)
- [frontend/lib/src/components/core/Block/ElementContainerConfig.test.ts](frontend/lib/src/components/core/Block/ElementContainerConfig.test.ts)
- [frontend/lib/src/components/core/Block/ElementContainerConfig.ts](frontend/lib/src/components/core/Block/ElementContainerConfig.ts)
- [frontend/lib/src/components/core/Block/ElementNodeRenderer.test.tsx](frontend/lib/src/components/core/Block/ElementNodeRenderer.test.tsx)
- [frontend/lib/src/components/core/Block/ElementNodeRenderer.tsx](frontend/lib/src/components/core/Block/ElementNodeRenderer.tsx)
- [frontend/lib/src/components/elements/Help/Help.test.tsx](frontend/lib/src/components/elements/Help/Help.test.tsx)
- [frontend/lib/src/components/elements/Help/Help.tsx](frontend/lib/src/components/elements/Help/Help.tsx)
- [frontend/lib/src/components/elements/Help/styled-components.ts](frontend/lib/src/components/elements/Help/styled-components.ts)
- [frontend/lib/src/components/shared/TooltipIcon/TooltipIcon.tsx](frontend/lib/src/components/shared/TooltipIcon/TooltipIcon.tsx)
- [frontend/lib/src/components/widgets/BaseWidget/WidgetLabelHelpIcon.tsx](frontend/lib/src/components/widgets/BaseWidget/WidgetLabelHelpIcon.tsx)
- [frontend/lib/src/theme/utils.test.ts](frontend/lib/src/theme/utils.test.ts)
- [frontend/lib/src/theme/utils.ts](frontend/lib/src/theme/utils.ts)
- [lib/streamlit/config.py](lib/streamlit/config.py)
- [lib/streamlit/git_util.py](lib/streamlit/git_util.py)
- [lib/streamlit/runtime/app_session.py](lib/streamlit/runtime/app_session.py)
- [lib/streamlit/runtime/caching/hashing.py](lib/streamlit/runtime/caching/hashing.py)
- [lib/streamlit/util.py](lib/streamlit/util.py)
- [lib/tests/streamlit/config_test.py](lib/tests/streamlit/config_test.py)
- [lib/tests/streamlit/git_util_test.py](lib/tests/streamlit/git_util_test.py)
- [lib/tests/streamlit/proto_compatibility_test.py](lib/tests/streamlit/proto_compatibility_test.py)
- [lib/tests/streamlit/runtime/app_session_test.py](lib/tests/streamlit/runtime/app_session_test.py)
- [lib/tests/streamlit/runtime/caching/hashing_test.py](lib/tests/streamlit/runtime/caching/hashing_test.py)
- [lib/tests/streamlit/util_test.py](lib/tests/streamlit/util_test.py)
- [proto/streamlit/proto/ArrowData.proto](proto/streamlit/proto/ArrowData.proto)
- [proto/streamlit/proto/AuthRedirect.proto](proto/streamlit/proto/AuthRedirect.proto)
- [proto/streamlit/proto/BackMsg.proto](proto/streamlit/proto/BackMsg.proto)
- [proto/streamlit/proto/BidiComponent.proto](proto/streamlit/proto/BidiComponent.proto)
- [proto/streamlit/proto/Common.proto](proto/streamlit/proto/Common.proto)
- [proto/streamlit/proto/Element.proto](proto/streamlit/proto/Element.proto)
- [proto/streamlit/proto/ForwardMsg.proto](proto/streamlit/proto/ForwardMsg.proto)
- [proto/streamlit/proto/GitInfo.proto](proto/streamlit/proto/GitInfo.proto)
- [proto/streamlit/proto/NewSession.proto](proto/streamlit/proto/NewSession.proto)
- [proto/streamlit/proto/WidgetStates.proto](proto/streamlit/proto/WidgetStates.proto)

</details>



This page details the Streamlit message protocol, focusing on the `ForwardMsg` and `BackMsg` protobuf schemas. It covers how these messages facilitate communication between the Streamlit backend and frontend, including session initialization (`NewSession`), UI updates (`Delta`), widget state synchronization (`WidgetStates`), and backend operations. It also touches upon message caching and deduplication mechanisms.

## Protocol Buffer Definitions

Streamlit uses Protocol Buffers (protobuf) for efficient, language-agnostic data serialization between its Python backend and TypeScript/React frontend. The core message types for this communication are `ForwardMsg` (backend to frontend) and `BackMsg` (frontend to backend).

The protobuf definitions are located in the `proto/streamlit/proto/` directory.
- `ForwardMsg.proto`: Defines messages sent from the Streamlit server to the client.
- `BackMsg.proto`: Defines messages sent from the Streamlit client to the server.
- `NewSession.proto`: Defines the initial message sent when a new session is established.
- `WidgetStates.proto`: Defines messages related to widget state synchronization.
- `Element.proto`: Defines the various UI elements that can be rendered.
- `Common.proto`: Contains common definitions used across multiple messages.

Sources:
- [proto/streamlit/proto/ForwardMsg.proto]()
- [proto/streamlit/proto/BackMsg.proto]()
- [proto/streamlit/proto/NewSession.proto]()
- [proto/streamlit/proto/WidgetStates.proto]()
- [proto/streamlit/proto/Element.proto]()
- [proto/streamlit/proto/Common.proto]()

## ForwardMsg: Backend to Frontend Communication

The `ForwardMsg` protobuf is the primary mechanism for the Streamlit backend to send updates and instructions to the frontend. It's a oneof message, meaning it can contain only one of several possible message types at a time.

```mermaid
graph TD
    subgraph "Streamlit Backend"
        PythonApp[Python Application] --> ScriptRunner
        ScriptRunner --> AppSession
        AppSession -- "Generates UI updates, state changes" --> ForwardMsgQueue
        ForwardMsgQueue -- "Sends messages via WebSocket" --> WebSocketServer
    end

    subgraph "Streamlit Frontend"
        WebSocketClient -- "Receives messages" --> ConnectionManager
        ConnectionManager -- "Dispatches messages" --> AppRoot[React AppRoot Component]
        AppRoot -- "Processes UI updates" --> RenderTree[Render Tree]
        RenderTree -- "Renders elements" --> UIElements[UI Elements]
    end

    WebSocketServer -- "ForwardMsg (WebSocket)" --> WebSocketClient

    style PythonApp fill:#f9f,stroke:#333,stroke-width:2px
    style ScriptRunner fill:#bbf,stroke:#333,stroke-width:2px
    style AppSession fill:#bbf,stroke:#333,stroke-width:2px
    style ForwardMsgQueue fill:#ccf,stroke:#333,stroke-width:2px
    style WebSocketServer fill:#cfc,stroke:#333,stroke-width:2px
    style WebSocketClient fill:#cfc,stroke:#333,stroke-width:2px
    style ConnectionManager fill:#bbf,stroke:#333,stroke-width:2px
    style AppRoot fill:#bbf,stroke:#333,stroke-width:2px
    style RenderTree fill:#ccf,stroke:#333,stroke-width:2px
    style UIElements fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram: ForwardMsg Data Flow**

Sources:
- [lib/streamlit/runtime/app_session.py:49]()
- [proto/streamlit/proto/ForwardMsg.proto]()

### Key ForwardMsg Types

1.  **`NewSession`**:
    This is the very first message sent to a new client connection. It contains initialization data that does not change between reruns, such as user information, environment details, session status, and global configuration options.
    -   `Initialize`: Contains `UserInfo`, `EnvironmentInfo`, `SessionStatus`, `session_id`, `is_hello`, and `recommend_skills_install` flags.
    -   `Config`: Reflects configuration options from `config.toml` (e.g., `gather_usage_stats`, `max_cached_message_age`, `allow_run_on_save`, `hide_top_bar`, `hide_sidebar_nav`, `toolbar_mode`).
    -   `CustomThemeConfig`: Defines custom theme settings, including colors, fonts, and other styling options.
    -   `app_pages`: A list of all pages in a multi-page app.
    -   `script_run_id`: A unique ID for the current script execution.
    -   `name`, `main_script_path`, `page_script_hash`, `main_script_hash`: Information about the running script.
    -   `fragment_ids_this_run`: IDs of fragments being executed in the current run.

    The `AppSession` class is responsible for constructing and sending the `NewSession` message upon client connection.
    The `_generate_scriptrun_id()` function generates a unique ID for each script execution.
    The `CustomThemeConfig` can be influenced by `st.set_option` for scriptable options like `client.showErrorDetails`.

    Sources:
    - [proto/streamlit/proto/NewSession.proto:26-64]()
    - [proto/streamlit/proto/NewSession.proto:71-136]()
    - [proto/streamlit/proto/NewSession.proto:140-164]()
    - [lib/streamlit/runtime/app_session.py:170-179]()
    - [lib/streamlit/runtime/app_session.py:153-156]()
    - [lib/streamlit/config.py:154-199]()
    - [lib/tests/streamlit/config_test.py:155-176]()

2.  **`Delta`**:
    Represents a change to the UI. When `st.write` or other `st.` commands are called, they generate `Delta` messages. These deltas are applied to the frontend's render tree to update the UI. A `Delta` message typically contains an `Element` protobuf, which describes the specific UI component to add, update, or remove.

    Sources:
    - [proto/streamlit/proto/ForwardMsg.proto]() (implicitly, as `Delta` is a field within `ForwardMsg`)
    - [proto/streamlit/proto/Element.proto]()

3.  **`PageConfig`**:
    Sent to update the page configuration, such as title, favicon, layout, and sidebar state.

4.  **`SessionState`**:
    Contains the current state of `st.session_state` variables.

5.  **`ScriptFinished`**:
    Indicates that the script has completed execution.

6.  **`UpdateWidgets`**:
    Sent to update the state of widgets on the frontend. This is typically triggered by user interaction with widgets.

7.  **`ClearCache`**:
    Instructs the frontend to clear its cache of certain data.

8.  **`PageChanged`**:
    Notifies the frontend that the active page in a multi-page app has changed.

9.  **`BackMsg`**:
    This is a special `ForwardMsg` type that wraps a `BackMsg` from the server to the client. This is used for specific backend operations initiated by the client.

## BackMsg: Frontend to Backend Communication

The `BackMsg` protobuf is used by the Streamlit frontend to send information and user interactions back to the Python backend. Like `ForwardMsg`, it's a oneof message.

```mermaid
graph TD
    subgraph "Streamlit Frontend"
        UIElements[UI Elements] -- "User Interaction (e.g., widget change)" --> ConnectionManager
        ConnectionManager -- "Generates BackMsg" --> WebSocketClient
        WebSocketClient -- "Sends messages via WebSocket" --> WebSocketServer
    end

    subgraph "Streamlit Backend"
        WebSocketServer -- "Receives messages" --> AppSession
        AppSession -- "Processes messages" --> ScriptRunner
        ScriptRunner -- "Triggers script rerun, updates state" --> PythonApp[Python Application]
    end

    WebSocketClient -- "BackMsg (WebSocket)" --> WebSocketServer

    style UIElements fill:#f9f,stroke:#333,stroke-width:2px
    style ConnectionManager fill:#bbf,stroke:#333,stroke-width:2px
    style WebSocketClient fill:#cfc,stroke:#333,stroke-width:2px
    style WebSocketServer fill:#cfc,stroke:#333,stroke-width:2px
    style AppSession fill:#bbf,stroke:#333,stroke-width:2px
    style ScriptRunner fill:#bbf,stroke:#333,stroke-width:2px
    style PythonApp fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram: BackMsg Data Flow**

Sources:
- [proto/streamlit/proto/BackMsg.proto]()

### Key BackMsg Types

1.  **`ClientState`**:
    Contains the current state of the client, including widget values (`widget_states`), query parameters (`query_params`), and page navigation information (`page_info`). This is crucial for synchronizing user interactions with the backend.
    The `AppSession` processes `ClientState` messages to update the backend's understanding of the frontend's state.
    The `sanitize_query_string` function is used to clean up query parameters received from the client.

    Sources:
    - [proto/streamlit/proto/ClientState_pb2.py]() (implicitly, as `ClientState` is a field within `BackMsg`)
    - [lib/streamlit/runtime/app_session.py:31]()
    - [lib/streamlit/runtime/app_session.py:55]()
    - [lib/streamlit/runtime/app_session.py:170-179]()

2.  **`RerunScript`**:
    Requests the backend to rerun the current script. This can be triggered by user actions like clicking a button or changing a widget value. The `RerunData` field can specify details about the rerun, such as `query_params` or `page_script_hash`.

    Sources:
    - [lib/streamlit/runtime/app_session.py:53]()

3.  **`SetPage`**:
    Requests a change to the active page in a multi-page app.

4.  **`StopScript`**:
    Requests the backend to stop the currently running script.

5.  **`ClearAndRerunDebugger`**:
    Used for debugging purposes, to clear the debugger state and rerun the script.

6.  **`FileManagerInfo`**:
    Provides information about files managed by the frontend, such as uploaded files.

7.  **`ComponentInstance`**:
    Messages from custom components.

8.  **`BackendOperation`**:
    Requests the backend to perform a specific operation, such as fetching file URLs (`FileURLsRequest`) or dismissing skills nudges (`DismissSkillsNudgeHandler`). The `BackendOperationDispatcher` handles these requests.

    Sources:
    - [lib/streamlit/runtime/app_session.py:42-47]()
    - [lib/streamlit/runtime/app_session.py:67-68]()

## Message Caching and Deduplication

Streamlit employs caching mechanisms to optimize message transmission and reduce redundant updates.

-   **`max_cached_message_age`**: A configuration option (`global.maxCachedMessageAge`) that controls how long messages are cached on the backend. This helps in replaying messages to new client connections or during reruns without re-generating them.
    The `Config` message in `NewSession` includes this value.

    Sources:
    - [proto/streamlit/proto/NewSession.proto:144]()
    - [lib/streamlit/config.py:140]()

-   **Hashing**: Streamlit uses hashing to identify unique messages and avoid sending identical content multiple times. The `util.calc_hash` and `util.create_fast_hasher` functions are used for generating fast hashes of data. This is particularly useful for caching large data structures or media files.

    Sources:
    - [lib/streamlit/util.py:87-96]()
    - [lib/streamlit/util.py:69-84]()
    - [lib/tests/streamlit/util_test.py:59-128]()

-   **ForwardMsgQueue**: The `ForwardMsgQueue` in the backend manages outgoing `ForwardMsg`s. It can deduplicate messages and ensure that only necessary updates are sent to the frontend.

    Sources:
    - [lib/streamlit/runtime/forward_msg_queue.py]() (implicitly, as it's mentioned in `AppSession`'s imports)
    - [lib/streamlit/runtime/app_session.py:49]()

## Backend Operations

The `BackendOperation` message in `BackMsg` allows the frontend to request specific actions from the backend. These operations are handled by various handlers within the `backend_operation_handler` module.

```mermaid
graph TD
    Frontend[Frontend] -- "BackMsg.backend_operation" --> AppSession
    AppSession -- "Dispatches operation" --> BackendOperationDispatcher
    BackendOperationDispatcher -- "Handles FileURLsRequest" --> DeferredFileHandler
    BackendOperationDispatcher -- "Handles DismissSkillsNudge" --> DismissSkillsNudgeHandler
    BackendOperationDispatcher -- "Handles InstallSkills" --> InstallSkillsHandler
    DeferredFileHandler -- "Responds with FileURLs" --> AppSession
    DismissSkillsNudgeHandler -- "Updates user preferences" --> AppSession
    InstallSkillsHandler -- "Performs installation" --> AppSession
    AppSession -- "ForwardMsg.file_urls_response" --> Frontend
    AppSession -- "ForwardMsg.update_user_info" --> Frontend
```
**Diagram: Backend Operation Handling**

Key handlers include:
-   **`DeferredFileHandler`**: Manages requests for file URLs, often used for media files or data downloads.
-   **`DismissSkillsNudgeHandler`**: Handles requests to dismiss the "install skills" nudge, updating user preferences.
-   **`InstallSkillsHandler`**: Processes requests to install Streamlit skills.

Sources:
- [lib/streamlit/runtime/backend_operation_handler.py]() (implicitly, as it's mentioned in `AppSession`'s imports)
- [lib/streamlit/runtime/app_session.py:42-47]()
- [proto/streamlit/proto/BackMsg.proto]() (implicitly, as `BackendOperation` is a field within `BackMsg`)
- [proto/streamlit/proto/Common.proto]() (for `FileURLsRequest`, `FileURLs`)

## Widget States

Widget states are synchronized between the frontend and backend using `WidgetStates` messages. When a user interacts with a widget on the frontend, a `BackMsg` containing `ClientState` with updated `widget_states` is sent to the backend. The backend then processes these updates, potentially triggering a script rerun, and sends back `ForwardMsg`s to update the UI.

The `util.ReadOnlyAttributeDictionary` is used for widget state return values (e.g., from `st.dataframe` selections) to prevent direct mutation by the user, ensuring that state changes are properly synchronized through the Streamlit lifecycle.

Sources:
- [proto/streamlit/proto/WidgetStates.proto]()
- [lib/streamlit/util.py:132-179]()
- [lib/tests/streamlit/util_test.py:131-189]()

---

# Page: Type Detection & Data Formats

# Type Detection & Data Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/__snapshots__/linux/st_markdown_test/st_markdown-unsafe_allow_html_with_help[webkit].png](e2e_playwright/__snapshots__/linux/st_markdown_test/st_markdown-unsafe_allow_html_with_help[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_pydeck_chart_test/st_pydeck_chart-globe_view[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_pydeck_chart_test/st_pydeck_chart-globe_view[dark_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_pydeck_chart_test/st_pydeck_chart-globe_view[light_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_pydeck_chart_test/st_pydeck_chart-globe_view[light_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_pydeck_chart_test/st_pydeck_chart-orbit_point_cloud[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_pydeck_chart_test/st_pydeck_chart-orbit_point_cloud[dark_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_pydeck_chart_test/st_pydeck_chart-orbit_point_cloud[light_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_pydeck_chart_test/st_pydeck_chart-orbit_point_cloud[light_theme-chromium].png)
- [e2e_playwright/st_map.py](e2e_playwright/st_map.py)
- [e2e_playwright/st_map_test.py](e2e_playwright/st_map_test.py)
- [e2e_playwright/st_pydeck_chart.py](e2e_playwright/st_pydeck_chart.py)
- [e2e_playwright/st_pydeck_chart_test.py](e2e_playwright/st_pydeck_chart_test.py)
- [frontend/lib/src/components/elements/DeckGlJsonChart/DeckGlJsonChart.test.tsx](frontend/lib/src/components/elements/DeckGlJsonChart/DeckGlJsonChart.test.tsx)
- [frontend/lib/src/components/elements/DeckGlJsonChart/DeckGlJsonChart.tsx](frontend/lib/src/components/elements/DeckGlJsonChart/DeckGlJsonChart.tsx)
- [frontend/lib/src/components/elements/DeckGlJsonChart/types.ts](frontend/lib/src/components/elements/DeckGlJsonChart/types.ts)
- [frontend/lib/src/components/elements/DeckGlJsonChart/useDeckGl.test.tsx](frontend/lib/src/components/elements/DeckGlJsonChart/useDeckGl.test.tsx)
- [frontend/lib/src/components/elements/DeckGlJsonChart/useDeckGl.tsx](frontend/lib/src/components/elements/DeckGlJsonChart/useDeckGl.tsx)
- [frontend/lib/src/components/elements/DeckGlJsonChart/utils/jsonConverter.test.ts](frontend/lib/src/components/elements/DeckGlJsonChart/utils/jsonConverter.test.ts)
- [frontend/lib/src/components/elements/DeckGlJsonChart/utils/jsonConverter.ts](frontend/lib/src/components/elements/DeckGlJsonChart/utils/jsonConverter.ts)
- [frontend/lib/src/components/elements/Markdown/Markdown.test.tsx](frontend/lib/src/components/elements/Markdown/Markdown.test.tsx)
- [frontend/lib/src/components/elements/Markdown/Markdown.tsx](frontend/lib/src/components/elements/Markdown/Markdown.tsx)
- [lib/streamlit/__init__.py](lib/streamlit/__init__.py)
- [lib/streamlit/components/v1/component_arrow.py](lib/streamlit/components/v1/component_arrow.py)
- [lib/streamlit/cursor.py](lib/streamlit/cursor.py)
- [lib/streamlit/dataframe_util.py](lib/streamlit/dataframe_util.py)
- [lib/streamlit/delta_generator.py](lib/streamlit/delta_generator.py)
- [lib/streamlit/elements/alert.py](lib/streamlit/elements/alert.py)
- [lib/streamlit/elements/arrow.py](lib/streamlit/elements/arrow.py)
- [lib/streamlit/elements/deck_gl_json_chart.py](lib/streamlit/elements/deck_gl_json_chart.py)
- [lib/streamlit/elements/heading.py](lib/streamlit/elements/heading.py)
- [lib/streamlit/elements/json.py](lib/streamlit/elements/json.py)
- [lib/streamlit/elements/lib/built_in_chart_utils.py](lib/streamlit/elements/lib/built_in_chart_utils.py)
- [lib/streamlit/elements/lib/pandas_styler_utils.py](lib/streamlit/elements/lib/pandas_styler_utils.py)
- [lib/streamlit/elements/map.py](lib/streamlit/elements/map.py)
- [lib/streamlit/elements/markdown.py](lib/streamlit/elements/markdown.py)
- [lib/streamlit/elements/plotly_chart.py](lib/streamlit/elements/plotly_chart.py)
- [lib/streamlit/elements/progress.py](lib/streamlit/elements/progress.py)
- [lib/streamlit/elements/spinner.py](lib/streamlit/elements/spinner.py)
- [lib/streamlit/elements/text.py](lib/streamlit/elements/text.py)
- [lib/streamlit/elements/vega_charts.py](lib/streamlit/elements/vega_charts.py)
- [lib/streamlit/elements/widgets/data_editor.py](lib/streamlit/elements/widgets/data_editor.py)
- [lib/streamlit/elements/write.py](lib/streamlit/elements/write.py)
- [lib/streamlit/logger.py](lib/streamlit/logger.py)
- [lib/streamlit/string_util.py](lib/streamlit/string_util.py)
- [lib/streamlit/type_util.py](lib/streamlit/type_util.py)
- [lib/tests/streamlit/cursor_test.py](lib/tests/streamlit/cursor_test.py)
- [lib/tests/streamlit/dataframe_util_test.py](lib/tests/streamlit/dataframe_util_test.py)
- [lib/tests/streamlit/delta_generator_test.py](lib/tests/streamlit/delta_generator_test.py)
- [lib/tests/streamlit/elements/alert_test.py](lib/tests/streamlit/elements/alert_test.py)
- [lib/tests/streamlit/elements/arrow_dataframe_test.py](lib/tests/streamlit/elements/arrow_dataframe_test.py)
- [lib/tests/streamlit/elements/data_editor_test.py](lib/tests/streamlit/elements/data_editor_test.py)
- [lib/tests/streamlit/elements/heading_test.py](lib/tests/streamlit/elements/heading_test.py)
- [lib/tests/streamlit/elements/map_test.py](lib/tests/streamlit/elements/map_test.py)
- [lib/tests/streamlit/elements/markdown_test.py](lib/tests/streamlit/elements/markdown_test.py)
- [lib/tests/streamlit/elements/progress_test.py](lib/tests/streamlit/elements/progress_test.py)
- [lib/tests/streamlit/elements/pydeck_test.py](lib/tests/streamlit/elements/pydeck_test.py)
- [lib/tests/streamlit/logger_test.py](lib/tests/streamlit/logger_test.py)
- [lib/tests/streamlit/spinner_test.py](lib/tests/streamlit/spinner_test.py)
- [lib/tests/streamlit/streamlit_test.py](lib/tests/streamlit/streamlit_test.py)
- [lib/tests/streamlit/string_util_test.py](lib/tests/streamlit/string_util_test.py)
- [lib/tests/streamlit/type_util_test.py](lib/tests/streamlit/type_util_test.py)
- [lib/tests/streamlit/typing/alert_types.py](lib/tests/streamlit/typing/alert_types.py)
- [lib/tests/streamlit/typing/code_types.py](lib/tests/streamlit/typing/code_types.py)
- [lib/tests/streamlit/typing/heading_types.py](lib/tests/streamlit/typing/heading_types.py)
- [lib/tests/streamlit/typing/html_types.py](lib/tests/streamlit/typing/html_types.py)
- [lib/tests/streamlit/typing/json_types.py](lib/tests/streamlit/typing/json_types.py)
- [lib/tests/streamlit/typing/markdown_types.py](lib/tests/streamlit/typing/markdown_types.py)
- [lib/tests/streamlit/typing/pdf_types.py](lib/tests/streamlit/typing/pdf_types.py)
- [lib/tests/streamlit/typing/spinner_types.py](lib/tests/streamlit/typing/spinner_types.py)
- [lib/tests/streamlit/typing/text_types.py](lib/tests/streamlit/typing/text_types.py)
- [lib/tests/streamlit/write_test.py](lib/tests/streamlit/write_test.py)
- [proto/streamlit/proto/DeckGlJsonChart.proto](proto/streamlit/proto/DeckGlJsonChart.proto)
- [proto/streamlit/proto/Progress.proto](proto/streamlit/proto/Progress.proto)

</details>



This page details Streamlit's mechanisms for detecting Python object types and handling various data formats, particularly focusing on `type_util`, `dataframe_util`, Arrow conversion, and how these are used to render data in the frontend. It also covers the `DataFormat` enum and the concept of unevaluated data objects.

## Purpose and Scope

Streamlit needs to intelligently display a wide variety of Python objects. This requires robust type detection to determine the most appropriate rendering method (e.g., a Pandas DataFrame should be rendered as an interactive table, while a Matplotlib figure should be displayed as an image). The `type_util` module provides utilities for type checking without importing potentially expensive modules, while `dataframe_util` focuses on identifying and converting DataFrame-like objects. Data is often converted to Apache Arrow format for efficient serialization and transmission to the frontend.

## Type Detection with `type_util`

The `streamlit.type_util` module [lib/streamlit/type_util.py:15-17]() provides functions to identify the type of a Python object, often without requiring the import of the actual module, which can be computationally expensive. This is crucial for `st.write` [lib/streamlit/elements/write.py:109-110]() and other display functions that need to dynamically adapt their rendering based on the input type.

The core function is `is_type(obj, fqn_type_pattern)` [lib/streamlit/type_util.py:99-121](). It checks if an object's fully-qualified name (FQN) matches a given string or regular expression pattern. The FQN is obtained using `get_fqn_type(obj)` [lib/streamlit/type_util.py:145-147](), which in turn uses `get_fqn(the_type)` [lib/streamlit/type_util.py:140-142]() to construct the `module.type_name` string.

For example, `is_altair_chart(obj)` [lib/streamlit/type_util.py:197-199]() uses `is_type` with a regex `_ALTAIR_RE` [lib/streamlit/type_util.py:194]() to detect Altair chart objects. Similarly, `is_sympy_expression(obj)` [lib/streamlit/type_util.py:181-192]() uses `_SYMPY_RE` [lib/streamlit/type_util.py:178]() to identify SymPy expressions.

Other utility functions in `type_util` include:
- `is_bytes_like(obj)` [lib/streamlit/type_util.py:157-161](): Checks if an object is `bytes` or `bytearray`.
- `to_bytes(obj)` [lib/streamlit/type_util.py:164-175](): Converts bytes-like objects to `bytes`.
- `is_pillow_image(obj)` [lib/streamlit/type_util.py:205-208](): Detects Pillow image objects.
- `is_keras_model(obj)` [lib/streamlit/type_util.py:210-217](): Detects Keras model objects.
- `is_openai_chunk(obj)` [lib/streamlit/type_util.py:227-229]() and `is_openai_response_event(obj)` [lib/streamlit/type_util.py:232](): Detects OpenAI streaming response objects.

### `SupportsReprHtml` Protocol
The `SupportsReprHtml` protocol [lib/streamlit/type_util.py:69-70]() is used to identify objects that define a `_repr_html_` method. This method is called by `st.write` [lib/streamlit/elements/write.py:69-70]() to get an HTML representation of the object, which can then be rendered directly if `unsafe_allow_html=True` [lib/streamlit/elements/write.py:88-89](). If `unsafe_allow_html` is `False`, `st.write` falls back to `st.help` [lib/tests/streamlit/write_test.py:73-75]().

```mermaid
graph TD
    A[Python Object] --> B{is_type(obj, pattern)?};
    B -- Yes --> C[Specific Type Handler];
    B -- No --> D[Fallback / Default Rendering];

    subgraph type_util
        get_fqn_type(obj) --> B;
        get_fqn(type) --> get_fqn_type(obj);
        is_type(obj, pattern)
        is_sympy_expression(obj)
        is_altair_chart(obj)
        is_pillow_image(obj)
        is_keras_model(obj)
        is_openai_chunk(obj)
        is_openai_response_event(obj)
    end

    subgraph st.write
        st.write(obj) --> B;
        st.write(obj) -- if SupportsReprHtml and unsafe_allow_html --> E[st.html];
        st.write(obj) -- if SupportsReprHtml and not unsafe_allow_html --> F[st.help];
    end
```
**Diagram: Type Detection Flow**

Sources:
- [lib/streamlit/type_util.py:15-17]()
- [lib/streamlit/type_util.py:99-121]()
- [lib/streamlit/type_util.py:145-147]()
- [lib/streamlit/type_util.py:140-142]()
- [lib/streamlit/type_util.py:197-199]()
- [lib/streamlit/type_util.py:194]()
- [lib/streamlit/type_util.py:181-192]()
- [lib/streamlit/type_util.py:178]()
- [lib/streamlit/type_util.py:157-161]()
- [lib/streamlit/type_util.py:164-175]()
- [lib/streamlit/type_util.py:205-208]()
- [lib/streamlit/type_util.py:210-217]()
- [lib/streamlit/type_util.py:227-229]()
- [lib/streamlit/type_util.py:232]()
- [lib/streamlit/type_util.py:69-70]()
- [lib/streamlit/elements/write.py:109-110]()
- [lib/streamlit/elements/write.py:69-70]()
- [lib/streamlit/elements/write.py:88-89]()
- [lib/tests/streamlit/write_test.py:73-75]()

## Data Format Handling with `dataframe_util`

The `streamlit.dataframe_util` module is central to how Streamlit handles tabular data. It provides utilities for identifying, converting, and serializing various DataFrame-like objects into a consistent format, primarily Apache Arrow.

### `DataFormat` Enum
The `DataFormat` enum [lib/streamlit/dataframe_util.py:30-40]() defines the different types of data structures that Streamlit can recognize and process as tabular data.

```python
# lib/streamlit/dataframe_util.py
class DataFormat(Enum):
    UNKNOWN = 0
    PANDAS_DATAFRAME = 1
    PANDAS_SERIES = 2
    PANDAS_INDEX = 3
    NUMPY_ARRAY = 4
    LIST = 5
    SET = 6
    TUPLE = 7
    DICT = 8
    PYARROW_TABLE = 9
    PYARROW_ARRAY = 10
    PYARROW_CHUNKED_ARRAY = 11
    PYARROW_SCALAR = 12
    PANDAS_STYLER = 13
    DATAFRAME_LIKE = 14
    # This is used for dataframes that are not yet evaluated (e.g. Snowpark, Spark)
    UNEVALUATED_DATAFRAME = 15
```
This enum is used by `get_data_format(data)` [lib/streamlit/dataframe_util.py:43-100]() to determine the type of the input data.

### `is_dataframe_like(data)`
This function [lib/streamlit/dataframe_util.py:103-105]() checks if the input `data` is any of the recognized DataFrame-like formats (Pandas DataFrame, Series, Index, NumPy array, PyArrow Table, etc.). It's a quick way to determine if the data can be treated as tabular.

### `convert_anything_to_df(data)`
This is a crucial function [lib/streamlit/dataframe_util.py:108-149]() that attempts to convert various Python objects into a Pandas DataFrame. It handles:
- Existing Pandas DataFrames, Series, and Indexes.
- NumPy arrays.
- Lists, tuples, and sets (converted to DataFrames with a single column).
- Dictionaries (converted to DataFrames with keys as columns).
- PyArrow Tables.

### `_data_to_arrow_bytes(data, default_index=True)`
This internal function [lib/streamlit/dataframe_util.py:152-200]() is responsible for converting a Pandas DataFrame into its Apache Arrow IPC (Interprocess Communication) format as bytes. This is the primary serialization method for tabular data sent to the frontend. It uses `pyarrow.Table.from_pandas` and `pyarrow.ipc.new_file` to perform the conversion.

### `DataframeSourceManager` and Unevaluated Data Objects
Streamlit supports "unevaluated" data objects, such as Snowpark DataFrames or Spark DataFrames. These objects represent a computation that has not yet been executed. To handle these, Streamlit uses a `DataframeSourceManager` [lib/streamlit/runtime/dataframe_source_manager.py:19-20]() which stores these objects and provides a way to retrieve them later for evaluation.

When an unevaluated DataFrame is passed to a Streamlit element (e.g., `st.dataframe`), it's not immediately converted to Arrow. Instead, a `LazyDataframeProto` [lib/streamlit/proto/Dataframe_pb2.py:100-103]() is created, containing a unique ID that references the unevaluated object stored in the `DataframeSourceManager` [lib/streamlit/dataframe.py:100-101](). The actual data conversion to Arrow happens only when the frontend explicitly requests it, or when the data needs to be displayed.

This lazy evaluation approach improves performance by avoiding unnecessary computation and data transfer for large datasets that might not be fully displayed or interacted with.

```mermaid
graph TD
    A[Python Object] --> B{get_data_format(data)};
    B -- DataFormat.PANDAS_DATAFRAME --> C[Pandas DataFrame];
    B -- DataFormat.PANDAS_SERIES --> C;
    B -- DataFormat.NUMPY_ARRAY --> C;
    B -- DataFormat.LIST / TUPLE / SET --> C;
    B -- DataFormat.DICT --> C;
    B -- DataFormat.PYARROW_TABLE --> C;
    B -- DataFormat.UNEVALUATED_DATAFRAME --> D[LazyDataframeProto];

    C --> E{_data_to_arrow_bytes};
    E --> F[Arrow IPC Bytes];

    D --> G[DataframeSourceManager];
    G -- Frontend Request --> H[Evaluate & Convert to Arrow];
    H --> F;

    subgraph dataframe_util
        get_data_format(data)
        is_dataframe_like(data)
        convert_anything_to_df(data)
        _data_to_arrow_bytes(data)
        DataFormat
    end

    subgraph Data Flow
        A -- st.dataframe / st.table --> B;
        C -- convert_anything_to_df --> C;
        F -- Transmit to Frontend --> I[Frontend Rendering];
        D -- Transmit LazyDataframeProto --> I;
    end
```
**Diagram: Data Format Conversion Flow**

Sources:
- [lib/streamlit/dataframe_util.py:30-40]()
- [lib/streamlit/dataframe_util.py:43-100]()
- [lib/streamlit/dataframe_util.py:103-105]()
- [lib/streamlit/dataframe_util.py:108-149]()
- [lib/streamlit/dataframe_util.py:152-200]()
- [lib/streamlit/runtime/dataframe_source_manager.py:19-20]()
- [lib/streamlit/proto/Dataframe_pb2.py:100-103]()
- [lib/streamlit/dataframe.py:100-101]()

## Public Typing Test Stubs

Streamlit provides public typing stubs in `streamlit.typing` [lib/streamlit/__init__.py:149]() to improve type checking for users. These stubs define the expected types for various Streamlit functions and objects, allowing tools like MyPy to perform static analysis.

For example, the `VegaLiteState` [lib/streamlit/elements/vega_charts.py:104-125]() and `DataEditorState` [lib/streamlit/elements/widgets/data_editor.py:118-148]() classes are defined with detailed type annotations, allowing users to understand the structure of the data returned by `st.vega_lite_chart` [lib/streamlit/elements/vega_charts.py:192-199]() and `st.data_editor` [lib/streamlit/elements/widgets/data_editor.py:171-187](). These are `ReadOnlyAttributeDictionary` instances, ensuring that the state cannot be directly modified by the user.

The `streamlit_test.py` [lib/tests/streamlit/streamlit_test.py:1-313]() and `delta_generator_test.py` [lib/tests/streamlit/delta_generator_test.py:1-1779]() files contain tests that ensure the public API, including its typing, remains consistent. `test_public_api` in `StreamlitTest` [lib/tests/streamlit/streamlit_test.py:154-163]() verifies that no symbols are accidentally added or removed from the `st` namespace. Similarly, `test_public_api` in `RunWarningTest` [lib/tests/streamlit/delta_generator_test.py:95-120]() checks the `DeltaGenerator` API.

Sources:
- [lib/streamlit/__init__.py:149]()
- [lib/streamlit/elements/vega_charts.py:104-125]()
- [lib/streamlit/elements/widgets/data_editor.py:118-148]()
- [lib/streamlit/elements/vega_charts.py:192-199]()
- [lib/streamlit/elements/widgets/data_editor.py:171-187]()
- [lib/tests/streamlit/streamlit_test.py:1-313]()
- [lib/tests/streamlit/delta_generator_test.py:1-1779]()
- [lib/tests/streamlit/streamlit_test.py:154-163]()
- [lib/tests/streamlit/delta_generator_test.py:95-120]()

---

# Page: Development Workflow

# Development Workflow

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
- [.cursor/.gitignore](.cursor/.gitignore)
- [.cursor/rules/overview.mdc](.cursor/rules/overview.mdc)
- [.cursor/rules/python.mdc](.cursor/rules/python.mdc)
- [.cursor/rules/skills.mdc](.cursor/rules/skills.mdc)
- [.cursor/rules/typescript.mdc](.cursor/rules/typescript.mdc)
- [.github/.gitignore](.github/.gitignore)
- [.github/actions/make_init/action.yml](.github/actions/make_init/action.yml)
- [.github/actions/playwright_install/action.yml](.github/actions/playwright_install/action.yml)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/instructions/python.instructions.md](.github/instructions/python.instructions.md)
- [.github/instructions/skills.instructions.md](.github/instructions/skills.instructions.md)
- [.github/instructions/typescript.instructions.md](.github/instructions/typescript.instructions.md)
- [.github/workflows/cli-regression.yml](.github/workflows/cli-regression.yml)
- [.github/workflows/enforce-pre-commit.yml](.github/workflows/enforce-pre-commit.yml)
- [.github/workflows/ensure-relative-imports.yml](.github/workflows/ensure-relative-imports.yml)
- [.github/workflows/js-tests.yml](.github/workflows/js-tests.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/performance.yml](.github/workflows/performance.yml)
- [.github/workflows/playwright-changed-files.yml](.github/workflows/playwright-changed-files.yml)
- [.github/workflows/playwright-custom-components.yml](.github/workflows/playwright-custom-components.yml)
- [.github/workflows/playwright.yml](.github/workflows/playwright.yml)
- [.github/workflows/pr-preview.yml](.github/workflows/pr-preview.yml)
- [.github/workflows/python-bare-executions.yml](.github/workflows/python-bare-executions.yml)
- [.github/workflows/python-tests.yml](.github/workflows/python-tests.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/require-labels.yml](.github/workflows/require-labels.yml)
- [.github/workflows/semgrep.yml](.github/workflows/semgrep.yml)
- [.github/workflows/snapshot-hygiene.yml](.github/workflows/snapshot-hygiene.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [frontend/AGENTS.md](frontend/AGENTS.md)
- [lib/AGENTS.md](lib/AGENTS.md)
- [scripts/assets/code-review-instructions.md](scripts/assets/code-review-instructions.md)
- [scripts/generate_agent_rules.py](scripts/generate_agent_rules.py)
- [wiki/README.md](wiki/README.md)
- [wiki/code-style-guide.md](wiki/code-style-guide.md)
- [wiki/new-feature-guide.md](wiki/new-feature-guide.md)
- [wiki/release-process.md](wiki/release-process.md)

</details>



This document provides a high-level overview of the complete development lifecycle for Streamlit, from local environment setup and coding standards to automated testing, CI/CD pipelines, and final package distribution.

For detailed information about specific workflow areas, see the following child pages:
- **[Development Environment & Tools](#12.1)**: Setting up the dev environment, `uv` and `yarn` usage, pre-commit hooks, and the specs/wiki authoring process.
- **[CI/CD Pipeline](#12.2)**: Detailed breakdown of GitHub Actions workflows, test execution matrix, PR preview system, and the release process.
- **[Testing Infrastructure](#18)**: Deep dive into the multi-layer testing strategy including `AppTest`, Vitest, and Playwright.

## Overview of the Development Lifecycle

The Streamlit development process is orchestrated primarily through a `Makefile` that abstracts complex build and test sequences across the Python backend and TypeScript frontend.

```mermaid
graph TD
    subgraph "Local Development Space"
        SETUP["make init"] --> CODE["Edit Code"]
        CODE --> LINT["make python-lint<br/>make frontend-lint"]
        LINT --> UNIT["make python-tests<br/>make frontend-tests"]
        UNIT --> E2E["make run-e2e-test"]
    end

    subgraph "Code Entity Space"
        CODE_PY["lib/streamlit/"]
        CODE_TS["frontend/"]
        CODE_PROTO["proto/streamlit/proto/"]
        
        LINT_TOOL["ruff / oxlint"]
        UNIT_TOOL["pytest / vitest"]
        E2E_TOOL["playwright"]
    end

    CODE -.-> CODE_PY
    CODE -.-> CODE_TS
    CODE -.-> CODE_PROTO
    LINT -.-> LINT_TOOL
    UNIT -.-> UNIT_TOOL
    E2E -.-> E2E_TOOL

    E2E --> PR["Create Pull Request"]

    subgraph "CI/CD Space"
        PR --> GHA["GitHub Actions"]
        GHA --> MATRIX["Test Matrix<br/>(Python 3.9 - 3.12)"]
        MATRIX --> PREVIEW["PR Preview App"]
    end

    PREVIEW --> MERGE["Merge to develop"]
    MERGE --> RELEASE["Release Workflow"]
```

**Sources:** [CONTRIBUTING.md:78-91](), [.github/copilot-instructions.md:3-33](), [.github/workflows/pr-preview.yml:1-18]()

## Core Development Commands

The repository utilizes `uv` for Python dependency management and `yarn` for the frontend. The `Makefile` provides a unified interface for these tools.

| Command | Action | Implementation |
| :--- | :--- | :--- |
| `make init` | Full environment setup | `python-init`, `frontend-init`, `protobuf` [Makefile:66-68]() |
| `make protobuf` | Recompile communication layer | `protoc` for Python and JS [Makefile:100-125]() |
| `make python-tests` | Run backend unit tests | `uv run pytest lib/tests/` [Makefile:180-185]() |
| `make frontend-tests` | Run frontend unit tests | `yarn vitest` in `frontend/` [Makefile:227-231]() |
| `make run-e2e-test` | Run specific Playwright test | `uv run pytest e2e_playwright/` [Makefile:244-250]() |
| `make package` | Build distributable wheel | Compiles frontend and runs `setup.py` [Makefile:296-304]() |

**Sources:** [CONTRIBUTING.md:100-112](), [.github/copilot-instructions.md:43-79]()

## Automated Quality Gates (CI/CD)

Every pull request triggers a series of GitHub Actions to ensure stability across supported environments.

```mermaid
flowchart LR
    TRIGGER["PR / Push"] --> PY_TEST["python-tests.yml"]
    TRIGGER --> JS_TEST["js-tests.yml"]
    TRIGGER --> PW_TEST["playwright.yml"]
    TRIGGER --> PW_CHANGED["playwright-changed-files.yml"]
    
    subgraph "Verification Layer"
        PY_TEST --> PY_MAT["Matrix: Python 3.9-3.12<br/>Linters, Types, Unit Tests"]
        JS_TEST --> JS_COV["Vitest Coverage<br/>Knip Analysis, Linters, Types"]
        PW_TEST --> PW_BRW["Chromium / Firefox / Webkit<br/>Full E2E Suite"]
        PW_CHANGED --> PW_SUBSET["Subset of E2E Tests<br/>(Changed Files)"]
    end

    subgraph "Deployment Layer"
        PY_MAT --> WHL["Build .whl"]
        WHL --> S3["Upload to S3"]
        S3 --> COMMENT["Post PR Link"]
    end
```

### Key Workflows
- **`python-tests.yml`**: Executes the backend test suite across the full matrix of supported Python versions, including linters and type checkers [ .github/workflows/python-tests.yml:59-109]().
- **`js-tests.yml`**: Handles frontend linting, type checking, and unit testing with Vitest, along with Knip analysis for unused code [ .github/workflows/js-tests.yml:23-112]().
- **`playwright.yml`**: Runs the full suite of end-to-end tests to verify the integration between the React frontend and the Tornado backend across different browsers [ .github/workflows/playwright.yml:23-75]().
- **`playwright-changed-files.yml`**: Optimizes E2E testing by running only relevant tests based on changed files in a pull request, improving feedback speed [ .github/workflows/playwright-changed-files.yml:53-170]().
- **`pr-preview.yml`**: Builds a temporary version of Streamlit and generates a preview link for reviewers, facilitating easier review of UI changes [ .github/workflows/pr-preview.yml:135-210]().

**Sources:** [.github/workflows/python-tests.yml:1-109](), [.github/workflows/js-tests.yml:1-112](), [.github/workflows/playwright.yml:1-75](), [.github/workflows/playwright-changed-files.yml:1-170](), [.github/workflows/pr-preview.yml:1-210]()

## Release Process

Streamlit follows two primary release tracks:
1. **Nightly Builds**: Automated daily releases to `streamlit-nightly` on PyPI, triggered by a cron schedule [ .github/workflows/nightly.yml:1-6](). This workflow creates a new tag, updates version information, runs all tests, and then builds and uploads the wheel to S3 [ .github/workflows/nightly.yml:41-196]().
2. **Stable Releases**: Manually triggered workflows that perform final validations before publishing to the main `streamlit` package [ .github/workflows/release.yml:3-5](). This process includes running all tests, verifying the git tag against the codebase version, building the package, uploading to PyPI, and creating a GitHub release [ .github/workflows/release.yml:8-126]().

The release workflow ensures that the version defined in the git tag matches the version in the codebase via `scripts/verify_version.py` [ .github/workflows/release.yml:97-100]().

**Sources:** [.github/workflows/nightly.yml:1-196](), [.github/workflows/release.yml:1-128]()

---

# Page: Development Environment & Tools

# Development Environment & Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/.gitignore](.claude/.gitignore)
- [.claude/agents/fixing-pr.md](.claude/agents/fixing-pr.md)
- [.claude/agents/qa-testing-feature.md](.claude/agents/qa-testing-feature.md)
- [.claude/agents/reviewing-local-changes.md](.claude/agents/reviewing-local-changes.md)
- [.claude/agents/simplifying-local-changes.md](.claude/agents/simplifying-local-changes.md)
- [.claude/commands/fixing-pr.md](.claude/commands/fixing-pr.md)
- [.claude/commands/qa-testing-feature.md](.claude/commands/qa-testing-feature.md)
- [.claude/commands/reviewing-local-changes.md](.claude/commands/reviewing-local-changes.md)
- [.claude/commands/simplifying-local-changes.md](.claude/commands/simplifying-local-changes.md)
- [.claude/hooks/pre_bash_redirect.py](.claude/hooks/pre_bash_redirect.py)
- [.claude/hooks/stop_check.sh](.claude/hooks/stop_check.sh)
- [.claude/settings.json](.claude/settings.json)
- [.claude/skills/AGENTS.md](.claude/skills/AGENTS.md)
- [.claude/skills/addressing-pr-review-comments/SKILL.md](.claude/skills/addressing-pr-review-comments/SKILL.md)
- [.claude/skills/checking-changes/SKILL.md](.claude/skills/checking-changes/SKILL.md)
- [.claude/skills/finalizing-pr/SKILL.md](.claude/skills/finalizing-pr/SKILL.md)
- [.claude/skills/fixing-streamlit-ci/SKILL.md](.claude/skills/fixing-streamlit-ci/SKILL.md)
- [.claude/skills/implementing-feature/SKILL.md](.claude/skills/implementing-feature/SKILL.md)
- [.cursor/.gitignore](.cursor/.gitignore)
- [.cursor/hooks.json](.cursor/hooks.json)
- [.cursor/rules/overview.mdc](.cursor/rules/overview.mdc)
- [.cursor/rules/python.mdc](.cursor/rules/python.mdc)
- [.cursor/rules/skills.mdc](.cursor/rules/skills.mdc)
- [.cursor/rules/typescript.mdc](.cursor/rules/typescript.mdc)
- [.github/.gitignore](.github/.gitignore)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/instructions/python.instructions.md](.github/instructions/python.instructions.md)
- [.github/instructions/skills.instructions.md](.github/instructions/skills.instructions.md)
- [.github/instructions/typescript.instructions.md](.github/instructions/typescript.instructions.md)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [frontend/.oxlintrc.json](frontend/.oxlintrc.json)
- [frontend/AGENTS.md](frontend/AGENTS.md)
- [frontend/connection/src/DefaultStreamlitEndpoints.test.ts](frontend/connection/src/DefaultStreamlitEndpoints.test.ts)
- [frontend/eslint.config.mjs](frontend/eslint.config.mjs)
- [frontend/lib/src/SessionInfo.test.ts](frontend/lib/src/SessionInfo.test.ts)
- [frontend/lib/src/components/core/Maybe/Maybe.test.tsx](frontend/lib/src/components/core/Maybe/Maybe.test.tsx)
- [frontend/lib/src/components/core/Maybe/Maybe.tsx](frontend/lib/src/components/core/Maybe/Maybe.tsx)
- [frontend/lib/src/components/widgets/BidiComponent/utils/idBuilder.test.tsx](frontend/lib/src/components/widgets/BidiComponent/utils/idBuilder.test.tsx)
- [frontend/lib/src/components/widgets/DataFrame/menus/ButtonActionMenu.tsx](frontend/lib/src/components/widgets/DataFrame/menus/ButtonActionMenu.tsx)
- [frontend/lib/src/components/widgets/DataFrame/menus/ColumnMenu.test.tsx](frontend/lib/src/components/widgets/DataFrame/menus/ColumnMenu.test.tsx)
- [frontend/lib/src/components/widgets/DataFrame/menus/ColumnMenu.tsx](frontend/lib/src/components/widgets/DataFrame/menus/ColumnMenu.tsx)
- [frontend/lib/src/components/widgets/DataFrame/menus/FormattingMenu.test.tsx](frontend/lib/src/components/widgets/DataFrame/menus/FormattingMenu.test.tsx)
- [frontend/lib/src/components/widgets/DataFrame/menus/FormattingMenu.tsx](frontend/lib/src/components/widgets/DataFrame/menus/FormattingMenu.tsx)
- [frontend/lib/src/components/widgets/DataFrame/menus/StatisticsMenu.test.tsx](frontend/lib/src/components/widgets/DataFrame/menus/StatisticsMenu.test.tsx)
- [frontend/lib/src/components/widgets/DataFrame/menus/StatisticsMenu.tsx](frontend/lib/src/components/widgets/DataFrame/menus/StatisticsMenu.tsx)
- [frontend/lib/src/components/widgets/DataFrame/menus/styled-components.ts](frontend/lib/src/components/widgets/DataFrame/menus/styled-components.ts)
- [frontend/lib/src/hooks/useHoverSubmenu.ts](frontend/lib/src/hooks/useHoverSubmenu.ts)
- [frontend/lib/src/hooks/useScrollAnimation.ts](frontend/lib/src/hooks/useScrollAnimation.ts)
- [frontend/lib/src/hooks/useScrollToBottom.ts](frontend/lib/src/hooks/useScrollToBottom.ts)
- [frontend/lib/src/hooks/useStateRef.ts](frontend/lib/src/hooks/useStateRef.ts)
- [frontend/lib/src/util/formatNumber.test.ts](frontend/lib/src/util/formatNumber.test.ts)
- [frontend/lib/src/vendor/sprintf.js/sprintfjs.test.ts](frontend/lib/src/vendor/sprintf.js/sprintfjs.test.ts)
- [lib/AGENTS.md](lib/AGENTS.md)
- [lib/streamlit/git_util.py](lib/streamlit/git_util.py)
- [lib/streamlit/runtime/caching/hashing.py](lib/streamlit/runtime/caching/hashing.py)
- [lib/tests/streamlit/git_util_test.py](lib/tests/streamlit/git_util_test.py)
- [lib/tests/streamlit/runtime/caching/hashing_test.py](lib/tests/streamlit/runtime/caching/hashing_test.py)
- [proto/streamlit/proto/BackMsg.proto](proto/streamlit/proto/BackMsg.proto)
- [proto/streamlit/proto/ForwardMsg.proto](proto/streamlit/proto/ForwardMsg.proto)
- [proto/streamlit/proto/GitInfo.proto](proto/streamlit/proto/GitInfo.proto)
- [scripts/assets/code-review-instructions.md](scripts/assets/code-review-instructions.md)
- [scripts/generate_agent_rules.py](scripts/generate_agent_rules.py)
- [scripts/get_changed_files.py](scripts/get_changed_files.py)
- [scripts/log_agent_metrics.py](scripts/log_agent_metrics.py)
- [wiki/README.md](wiki/README.md)
- [wiki/code-style-guide.md](wiki/code-style-guide.md)
- [wiki/new-feature-guide.md](wiki/new-feature-guide.md)
- [wiki/release-process.md](wiki/release-process.md)

</details>



This page documents the development environment setup, code quality tooling, and pre-commit hooks used in the Streamlit repository. It covers the Python and TypeScript development dependencies, automated code formatting and linting, license header management, and local testing workflows.

## Development Dependencies

Streamlit uses a monorepo structure managed by `uv` for Python and `yarn` for the frontend. The development environment requires specific versions of linting and testing tools to ensure consistency.

### Python Development Dependencies

Python development dependencies are managed via `uv` using dependency groups defined in the root `pyproject.toml`.

| Tool | Purpose | Version Pinning |
|------|---------|-----------------|
| `uv` | Package and environment manager | `≥0.9.0` [Makefile:157-161]() |
| `ruff` | Python linter and formatter | `0.15.8` [pyproject.toml:63]() |
| `mypy` | Static type checker | `1.16.1 - 1.20` [pyproject.toml:66]() |
| `pytest` | Testing framework | `≥8.3.5` [pyproject.toml:93]() |
| `playwright`| E2E testing browser automation | `1.58.*` [pyproject.toml:125]() |

The `Makefile` provides targets to initialize the environment:
- `make python-init`: Installs dependencies using `uv sync` and sets up Playwright [Makefile:147-170]().
- `make init`: Full initialization including Python, Frontend, and Protobufs [Makefile:73-75]().

**Sources:** [Makefile:147-170](), [Makefile:73-75]()

### Frontend Development Dependencies

The frontend is a TypeScript/React application using Vite and Yarn workspaces [frontend/AGENTS.md:3-10]().

| Tool | Version / Purpose |
|------|-------------------|
| TypeScript | `v7` for type-checking, `v6` for `.d.ts` emit [frontend/AGENTS.md:3]() |
| Linters | `oxlint v1` + `eslint v10` [frontend/AGENTS.md:4]() |
| Formatter | `oxfmt v0.x` [frontend/AGENTS.md:5]() |
| Build Tool | `vite v8` [frontend/AGENTS.md:8]() |
| Test Runner| `vitest v5` & `react testing library v16` [frontend/AGENTS.md:9]() |

**Sources:** [frontend/AGENTS.md:1-10](), [.cursor/rules/typescript.mdc:9-18]()

## Pre-commit Hook System

Pre-commit hooks enforce standards before code is committed. The configuration in `.pre-commit-config.yaml` automatically runs formatters and validators on staged files.

### Hook Architecture

```mermaid
graph TB
    subgraph "Python Hooks (Ruff)"
        RuffCheck["ruff-check<br/>Linter + Fixes"]
        RuffFormat["ruff-format<br/>Code Formatter"]
    end
    
    subgraph "Frontend Hooks (Oxlint/Oxfmt)"
        OxLint["oxlint-frontend<br/>Fast JS/TS Linting"]
        OxFmt["oxfmt-frontend<br/>Fast JS/TS Formatting"]
    end
    
    subgraph "Local Validation Hooks"
        License["license-headers<br/>check_license_headers.py"]
        ProtoLint["proto-lint<br/>Buf Linting"]
        RuffSync["sync-ruff-version<br/>Syncs pyproject/pre-commit"]
        AgentRules["generate-agent-rules<br/>Updates AI instructions"]
    end

    RuffCheck -->|"pyproject.toml"| RuffFormat
    OxLint -->|".oxlintrc.json"| OxFmt
```

**Diagram: Pre-commit Hook Architecture**

### Python Linting and Formatting

Ruff handles both linting and formatting for Python files [pyproject.toml:169-210]().
- **Ruff Check**: Runs with `--fix` to automatically resolve simple violations [.pre-commit-config.yaml:27-29]().
- **Ruff Format**: Ensures consistent code style with a line length of 88 [.pre-commit-config.yaml:30-32](), [pyproject.toml:171]().

### Frontend Linting and Formatting

Streamlit has transitioned to **Oxlint** and **Oxfmt** for significantly faster frontend tooling [.pre-commit-config.yaml:35-51]().
- **Oxlint**: Targeted at `frontend/(app|lib|connection|utils|...)` files [.pre-commit-config.yaml:37-38]().
- **Oxfmt**: Used for JS/TS files as well as YAML and VSCode JSON configuration [.pre-commit-config.yaml:45-69]().

### License Header Management

The repository enforces Apache License headers using the `insert-license` hook [.pre-commit-config.yaml:120-204](). It targets:
- Python files (`.py`, `.pyi`) [.pre-commit-config.yaml:168-181]().
- Frontend files (`.ts`, `.tsx`, `.js`, `.jsx`, `.scss`) [.pre-commit-config.yaml:121-137]().
- Protobuf files (`.proto`) [.pre-commit-config.yaml:138-152]().

A custom script `scripts/check_license_headers.py` provides secondary validation [.pre-commit-config.yaml:70-75]().

**Sources:** [.pre-commit-config.yaml:21-116](), [pyproject.toml:169-210]()

## Ruff Configuration & Version Sync

Ruff is configured in the root `pyproject.toml` [pyproject.toml:169-210]().

### Rule Selection Strategy

Streamlit uses a "select all and ignore specific" strategy:
- `select = ["ALL"]` [pyproject.toml:197]().
- **Ignored Rule Sets**: `DTZ` (unsafe datetime), `PTH` (pathlib enforcement), `C90` (complexity), `FBT` (boolean trap) [pyproject.toml:204-207]().

### Version Synchronization

The script `scripts/sync_ruff_version.py` ensures that the Ruff version used in the pre-commit hook matches the version pinned in `pyproject.toml` [.pre-commit-config.yaml:99-104]().

```mermaid
graph LR
    PyProj["pyproject.toml<br/>[dependency-groups] dev"]
    PreHook[".pre-commit-config.yaml<br/>repo: ruff-pre-commit"]
    SyncScript["scripts/sync_ruff_version.py"]
    
    SyncScript -->|"Read Version"| PyProj
    SyncScript -->|"Update rev:"| PreHook
```

**Diagram: Ruff Version Synchronization**

**Sources:** [pyproject.toml:169-210](), [.pre-commit-config.yaml:99-104]()

## CLI & Runtime Development Tools

The Streamlit CLI and Runtime include tools to assist developers in managing configuration and credentials.

### Configuration Option Generation

The CLI dynamically generates Click options from the `ConfigOption` objects defined in the backend [lib/streamlit/web/cli.py:86-113]().

```mermaid
graph TD
    subgraph "Backend Entity Space"
        ConfigOption["class ConfigOption<br/>lib/streamlit/config_option.py"]
        Template["_config_options_template<br/>lib/streamlit/config.py"]
    end
    
    subgraph "CLI Entity Space"
        Decorator["function configurator_options<br/>lib/streamlit/web/cli.py:86"]
        Convert["function _convert_config_option_to_click_option<br/>lib/streamlit/web/cli.py:44"]
    end
    
    Template -->|"Iterate Options"| Decorator
    Decorator -->|"Map to Click"| Convert
    Convert -->|"Returns"| ClickOption["click.option()"]
```

**Diagram: Mapping Config Entities to CLI Entities**

### Credentials Management

The `Credentials` class handles the `.streamlit/credentials.toml` file [lib/streamlit/runtime/credentials.py:114](). During development, the CLI checks for activation via `check_credentials()` [lib/streamlit/runtime/credentials.py:337]().

**Sources:** [lib/streamlit/web/cli.py:44-113](), [lib/streamlit/runtime/credentials.py:114-355]()

## Authoring Process: Specs & Wiki

Streamlit uses a structured process for authoring technical specifications and documentation.

### Agent-Wiki Workflow

Developers and AI agents use the `agent-wiki` directory to share artifacts [AGENTS.md:83-88]().
- **Location**: `agent-wiki/` (cloned from `streamlit/streamlit.wiki.git`) [Makefile:54-58]().
- **Purpose**: Storing intermediate specs, plans, and implementation notes during a PR.
- **Sharing**: Artifacts are pushed to the wiki and linked in PR comments via the `sharing-pr-agent-artifacts` skill [.claude/skills/finalizing-pr/SKILL.md:116-118]().

### Rules Generation

To keep AI agents (Copilot, Claude, Cursor) in sync with the codebase, the project uses a generation script [scripts/generate_agent_rules.py]().
- **Source**: `AGENTS.md` (root and frontend-specific) [AGENTS.md:1]().
- **Output**: `.github/copilot-instructions.md`, `.cursor/rules/*.mdc`, and `.github/instructions/*.md` [scripts/generate_agent_rules.py]().

**Sources:** [AGENTS.md:83-91](), [.claude/skills/finalizing-pr/SKILL.md:116-118](), [Makefile:54-58]()

## Local Testing and Quality Checks

The `Makefile` is the primary entry point for all local quality checks [AGENTS.md:41-43]().

| Command | Action |
|---------|--------|
| `make check` | Runs all checks (format, lint, types, unit tests) on changed files [AGENTS.md:48](). |
| `make autofix` | Automatically fixes linting and formatting errors [AGENTS.md:50](). |
| `make python-tests` | Runs Python unit tests via `pytest` [Makefile:180-186](). |
| `make frontend-tests` | Runs frontend unit tests via `vitest` [AGENTS.md:67](). |
| `make debug <app.py>` | Starts backend and Vite dev server with hot-reload [AGENTS.md:75-82](). |

**Sources:** [AGENTS.md:41-82](), [Makefile:180-186]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/discovering-make-commands/SKILL.md](.claude/skills/discovering-make-commands/SKILL.md)
- [.cursor/rules/workflows.mdc](.cursor/rules/workflows.mdc)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/actions/make_init/action.yml](.github/actions/make_init/action.yml)
- [.github/actions/playwright_install/action.yml](.github/actions/playwright_install/action.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/instructions/workflows.instructions.md](.github/instructions/workflows.instructions.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/release.yml](.github/release.yml)
- [.github/workflows/AGENTS.md](.github/workflows/AGENTS.md)
- [.github/workflows/ai-fix-flaky-e2e-tests.yml](.github/workflows/ai-fix-flaky-e2e-tests.yml)
- [.github/workflows/ai-issue-triage.yml](.github/workflows/ai-issue-triage.yml)
- [.github/workflows/ai-pr-review.yml](.github/workflows/ai-pr-review.yml)
- [.github/workflows/ai-qa-testing.yml](.github/workflows/ai-qa-testing.yml)
- [.github/workflows/ai-test-coverage.yml](.github/workflows/ai-test-coverage.yml)
- [.github/workflows/ai-update-docs.yml](.github/workflows/ai-update-docs.yml)
- [.github/workflows/autofix.yml](.github/workflows/autofix.yml)
- [.github/workflows/bump-component-v2-lib.yml](.github/workflows/bump-component-v2-lib.yml)
- [.github/workflows/cherry-pick-to-release-branch.yml](.github/workflows/cherry-pick-to-release-branch.yml)
- [.github/workflows/cli-regression.yml](.github/workflows/cli-regression.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/enforce-pre-commit.yml](.github/workflows/enforce-pre-commit.yml)
- [.github/workflows/ensure-relative-imports.yml](.github/workflows/ensure-relative-imports.yml)
- [.github/workflows/fork-pr-welcome.yml](.github/workflows/fork-pr-welcome.yml)
- [.github/workflows/js-tests.yml](.github/workflows/js-tests.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/patch-release-branch-creation.yml](.github/workflows/patch-release-branch-creation.yml)
- [.github/workflows/performance.yml](.github/workflows/performance.yml)
- [.github/workflows/playwright-changed-files.yml](.github/workflows/playwright-changed-files.yml)
- [.github/workflows/playwright-custom-components.yml](.github/workflows/playwright-custom-components.yml)
- [.github/workflows/playwright.yml](.github/workflows/playwright.yml)
- [.github/workflows/pr-preview.yml](.github/workflows/pr-preview.yml)
- [.github/workflows/publish-component-v2-lib.yml](.github/workflows/publish-component-v2-lib.yml)
- [.github/workflows/python-bare-executions.yml](.github/workflows/python-bare-executions.yml)
- [.github/workflows/python-tests.yml](.github/workflows/python-tests.yml)
- [.github/workflows/release-branch-creation.yml](.github/workflows/release-branch-creation.yml)
- [.github/workflows/release-tag-and-pr-creation.yml](.github/workflows/release-tag-and-pr-creation.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/require-labels.yml](.github/workflows/require-labels.yml)
- [.github/workflows/semgrep.yml](.github/workflows/semgrep.yml)
- [.github/workflows/snapshot-autofix.yml](.github/workflows/snapshot-autofix.yml)
- [.github/workflows/snapshot-hygiene.yml](.github/workflows/snapshot-hygiene.yml)
- [.github/workflows/stale-prs.yml](.github/workflows/stale-prs.yml)
- [.github/workflows/update-browserslist-db.yml](.github/workflows/update-browserslist-db.yml)
- [.github/workflows/update-emojis-material-icons.yml](.github/workflows/update-emojis-material-icons.yml)
- [.github/workflows/update-python-lock.yml](.github/workflows/update-python-lock.yml)
- [lib/streamlit/emojis.py](lib/streamlit/emojis.py)
- [lib/streamlit/version.py](lib/streamlit/version.py)
- [lib/tests/scripts/__init__.py](lib/tests/scripts/__init__.py)
- [lib/tests/scripts/update_emojis_test.py](lib/tests/scripts/update_emojis_test.py)
- [lib/tests/scripts/update_name_test.py](lib/tests/scripts/update_name_test.py)
- [scripts/cli_regression_tests.py](scripts/cli_regression_tests.py)
- [scripts/cli_smoke_tests.py](scripts/cli_smoke_tests.py)
- [scripts/create_release.py](scripts/create_release.py)
- [scripts/create_release_branch.sh](scripts/create_release_branch.sh)
- [scripts/get_release_branch.py](scripts/get_release_branch.py)
- [scripts/pypi_nightly_create_tag.py](scripts/pypi_nightly_create_tag.py)
- [scripts/slack_notifications.py](scripts/slack_notifications.py)
- [scripts/update_e2e_snapshots.py](scripts/update_e2e_snapshots.py)
- [scripts/update_emojis.py](scripts/update_emojis.py)
- [scripts/update_material_icon_font_and_names.py](scripts/update_material_icon_font_and_names.py)
- [scripts/update_name.py](scripts/update_name.py)
- [scripts/update_version.py](scripts/update_version.py)

</details>



## Purpose and Scope

This document describes Streamlit's Continuous Integration and Continuous Deployment (CI/CD) infrastructure implemented through GitHub Actions workflows. It covers the automated testing, validation, building, and deployment processes that run on every code change. For information about local development tools and pre-commit hooks, see [Development Environment & Tools](). For information about the build system that produces artifacts, see [Build System & Monorepo]().

The CI/CD pipeline ensures code quality through:
- Multi-version Python and JavaScript testing using `uv` and `yarn`.
- End-to-end browser testing with Playwright across Chromium, WebKit, and Firefox.
- Automated builds and artifact distribution to S3 and PyPI.
- PR preview deployments to Streamlit Community Cloud.
- Nightly and release builds for versioned distribution.

## Workflow Architecture Overview

The CI/CD system consists of multiple GitHub Actions workflows organized by purpose and trigger conditions. Workflows are defined in [.github/workflows/]() and use reusable composite actions from [.github/actions/]().

Title: CI/CD Workflow Trigger and Execution Flow
```mermaid
graph TB
    subgraph "Trigger Events"
        PR["Pull Request<br/>(opened, synchronize, reopened)"]
        Push["Push to develop"]
        Manual["Manual Dispatch<br/>(workflow_dispatch)"]
        Schedule["Scheduled<br/>(cron: nightly)"]
    end
    
    subgraph "Core Test Workflows"
        PyTests["python-tests.yml<br/>Job: py-unit-tests<br/>Job: py-integration-tests<br/>Job: py-min-deps-test"]
        JSTests["js-tests.yml<br/>Job: js-unit-tests"]
        Playwright["playwright.yml<br/>Job: playwright-e2e-tests"]
        PlaywrightChanged["playwright-changed-files.yml"]
    end
    
    subgraph "Validation Workflows"
        Labels["require-labels.yml<br/>Job: check-required-labels"]
        Semgrep["semgrep.yml"]
        CodeQL["codeql-analysis.yml"]
    end
    
    subgraph "Build & Deploy Workflows"
        PRPreview["pr-preview.yml<br/>Job: upload-whl<br/>Job: setup-preview"]
        Nightly["nightly.yml<br/>Job: create-nightly-tag<br/>Job: create-nightly-build"]
        Release["release.yml<br/>Job: build-release"]
    end
    
    PR -->|triggers| PyTests
    PR -->|triggers| JSTests
    PR -->|triggers| Playwright
    PR -->|triggers| PlaywrightChanged
    PR -->|triggers| Labels
    PR -->|triggers| PRPreview
    PR -->|triggers| CodeQL
    
    Push -->|triggers| PyTests
    Push -->|triggers| JSTests
    Push -->|triggers| Playwright
    Push -->|triggers| PRPreview
    Push -->|triggers| CodeQL
    
    Schedule -->|triggers| Nightly
    Nightly -->|workflow_call| PyTests
    Nightly -->|workflow_call| JSTests
    Nightly -->|workflow_call| Playwright
    
    Manual -->|triggers| Release
    Release -->|workflow_call| PyTests
    Release -->|workflow_call| JSTests
    Release -->|workflow_call| Playwright
```
Sources: [.github/workflows/pr-preview.yml:3-14](), [.github/workflows/python-tests.yml:3-16](), [.github/workflows/js-tests.yml:3-15](), [.github/workflows/nightly.yml:3-6](), [.github/workflows/release.yml:3-5](), [.github/workflows/codeql-analysis.yml:3-10]()

## Python Test Workflows

The Python testing workflow runs tests across multiple Python versions in parallel using a matrix strategy. It includes unit tests, integration tests, and minimum dependency validation.

Title: Python Test Execution Pipeline (python-tests.yml)
```mermaid
graph TB
    subgraph "python-tests.yml"
        BuildInfo["Job: build_info<br/>Action: build_info<br/>Outputs: PYTHON_VERSIONS"]
        
        subgraph "Matrix Job: py-unit-tests"
            PyUnitMin["Python MIN<br/>make python-lint<br/>make python-types<br/>make python-tests<br/>make cli-smoke-tests"]
            PyUnitMid["Python ..."]
            PyUnitMax["Python MAX"]
        end
        
        IntegrationTests["Job: py-integration-tests<br/>Python 3.12<br/>uv sync --group integration<br/>make python-integration-tests"]
        
        MinDepsTest["Job: py-min-deps-test<br/>Python MIN<br/>make update-min-deps<br/>uv pip install -r min-constraints-gen.txt"]
        
        CoverageReport["Job: py-coverage-report<br/>Download .coverage.*<br/>coverage combine"]
    end
    
    BuildInfo -->|matrix| PyUnitMin
    BuildInfo -->|matrix| PyUnitMid
    BuildInfo -->|matrix| PyUnitMax
    
    PyUnitMin -->|artifact| CoverageReport
    PyUnitMid -->|artifact| CoverageReport
    PyUnitMax -->|artifact| CoverageReport
    IntegrationTests -->|artifact| CoverageReport
    MinDepsTest -->|artifact| CoverageReport
```
Sources: [.github/workflows/python-tests.yml:37-77](), [.github/actions/build_info/action.yml:1-30]()

### Test Matrix Configuration
The `build_info` action dynamically determines the Python version matrix. It typically targets the minimum supported version (3.10), intermediate versions, and the maximum supported version (3.12+).
Sources: [.github/workflows/python-tests.yml:50-57](), [.github/actions/build_info/action.yml:1-30]()

### Test Execution Steps
1.  **Setup Environment**: Uses `.github/actions/make_init` which installs `uv`, setups the virtual environment, and compiles Protobufs via `make protobuf`. [.github/actions/make_init/action.yml:138-140]()
2.  **Code Quality**: Runs `make python-lint` (Ruff) and `make python-types` (Mypy). [.github/workflows/python-tests.yml:92-97]()
3.  **Execution**: Runs `make python-tests` (Pytest) and `make cli-smoke-tests`. [.github/workflows/python-tests.yml:98-101]()
4.  **Integration**: The `py-integration-tests` job runs Snowflake integration tests using secrets. It first installs integration dependencies via `uv sync --python python --locked --no-default-groups --group integration`. [.github/workflows/python-tests.yml:134-140]()

### Minimum Dependency Testing
The `py-min-deps-test` job ensures Streamlit remains compatible with the oldest versions of its dependencies. It force-reinstalls packages listed in `scripts/assets/min-constraints-gen.txt`. [.github/workflows/python-tests.yml:176-191]()

Sources: [.github/workflows/python-tests.yml:1-207]()

## JavaScript Test Workflows

The JavaScript testing workflow validates frontend code through unit tests, type checking, and license auditing.

Title: Frontend Validation Pipeline (js-tests.yml)
```mermaid
graph TB
    subgraph "js-unit-tests Steps"
        YarnDedupe["./scripts/check_yarn_dedupe.sh<br/>Ensure yarn.lock is deduped"]
        BuildLib["yarn workspaces foreach...<br/>Build @streamlit/lib"]
        AuditLicenses["./scripts/audit_frontend_licenses.py"]
        TypeSync["make frontend-typesync"]
        TypeCheck["make frontend-types"]
        Lint["make frontend-lint"]
        Knip["yarn knip<br/>Unused files/exports check"]
        ValidateNotices["make update-notices<br/>Check NOTICES file"]
        Tests["make frontend-tests<br/>Vitest execution"]
    end
    
    YarnDedupe --> BuildLib --> AuditLicenses --> TypeSync --> TypeCheck --> Lint --> Knip --> ValidateNotices --> Tests
```
Sources: [.github/workflows/js-tests.yml:45-101]()

### Knip and Coverage
-   **Knip**: The workflow runs `knip` to detect unused files, dependencies, and exports, failing the job if findings are discovered. [.github/workflows/js-tests.yml:57-74]()
-   **Coverage Comparison**: For PRs, `js-coverage-comment` downloads the coverage summary from the current run and compares it against the `develop` branch. It posts a comment if line coverage changes by more than 0.05%. [.github/workflows/js-tests.yml:170-203]()

Sources: [.github/workflows/js-tests.yml:1-186]()

## Playwright End-to-End Tests

Streamlit uses Playwright for browser-based end-to-end testing across Chromium, WebKit, and Firefox.

### Full Suite vs. Changed Files
-   **Full Suite (`playwright.yml`)**: Runs all E2E tests on a 64-core runner. It builds the frontend with `make frontend-with-profiler` and executes `pytest` with `-n auto`. The tests ignore `custom_components` and `load_testing` directories and exclude tests marked with `performance`. [.github/workflows/playwright.yml:23-71]()
-   **Changed Files (`playwright-changed-files.yml`)**: Optimizes CI by identifying which `.py` app scripts or `_test.py` files changed relative to the base branch. It only runs tests if between 1 and 5 files are affected within the `e2e_playwright` directory, excluding `custom_components`. [.github/workflows/playwright-changed-files.yml:97-174]()

### Test Statistics and Comparisons
The `check-e2e-test-count` job compares the total number of E2E tests in a PR against `develop`. If the count increases significantly (default threshold: 30), it posts a summary comment to the PR. This job is skipped for fork PRs due to token limitations. [.github/workflows/playwright.yml:76-200]()

Sources: [.github/workflows/playwright.yml:1-165](), [.github/workflows/playwright-changed-files.yml:1-170]()

## PR Preview System

The PR preview system builds wheel files and deploys preview applications for internal review.

Title: PR Preview and Artifact Distribution
```mermaid
graph TD
    InitialComment["Job: initial-pr-comment<br/>Create/Update PR comment (Building)"]
    
    subgraph "pr-preview.yml"
        BuildWhl["Job: upload-whl<br/>make package<br/>Upload to S3"]
        AnalyzeBundle["Job: analyze-frontend-bundle<br/>ANALYZE_BUNDLE=true<br/>Upload bundle-analysis.json/html"]
        SetupPreview["Job: setup-preview<br/>Push to core-previews repo"]
        UpdateComment["Job: update-pr-comment<br/>Update PR with S3/Preview links"]
    end
    
    InitialComment --> BuildWhl
    InitialComment --> AnalyzeBundle
    BuildWhl --> SetupPreview
    AnalyzeBundle --> UpdateComment
    SetupPreview --> UpdateComment
```
Sources: [.github/workflows/pr-preview.yml:20-101](), [.github/workflows/pr-preview.yml:135-229](), [.github/workflows/pr-preview.yml:681-716]()

### Bundle Analysis
The `analyze-frontend-bundle` job runs the Vite build with `ANALYZE_BUNDLE=true`, producing `bundle-analysis.json`. [.github/workflows/pr-preview.yml:104-133]() A downstream job `check-bundle-size` compares this against `develop` and warns if the gzip size increases by more than 0.5%. [.github/workflows/pr-preview.yml:421-550]()

Sources: [.github/workflows/pr-preview.yml:1-181]()

## Release Process

Streamlit supports automated nightly builds and manual official releases.

### Nightly Builds (`nightly.yml`)
1.  **Trigger**: Runs daily at 8:30 PM PST or 9:30 PM PDT via cron. [.github/workflows/nightly.yml:3-6]()
2.  **Tagging**: Executes `scripts/pypi_nightly_create_tag.py` and `scripts/update_version.py` to generate a development version (e.g., `1.31.0.dev20240115`). It also updates `lib/streamlit/__init__.py`, `lib/streamlit/version.py`, `pyproject.toml`, `lib/pyproject.toml`, `frontend/package.json`, and `uv.lock`. [.github/workflows/nightly.yml:41-58]()
3.  **Validation**: Runs the full suite of Python, JS, and Playwright tests against the new tag. [.github/workflows/nightly.yml:66-99]()
4.  **Publishing**: Builds the wheel and uploads it to an S3 bucket, then publishes to PyPI as `streamlit-nightly`. [.github/workflows/nightly.yml:175-211]()

### Official Releases (`release.yml`)
1.  **Trigger**: Manually triggered via `workflow_dispatch` on a git tag. [.github/workflows/release.yml:3-5]()
2.  **Verification**: Validates that the tag matches the version in the code and that a corresponding release branch exists using `scripts/get_release_branch.py` and `scripts/verify_version.py`. [.github/workflows/release.yml:83-100]()
3.  **Publishing**: Builds the final package and publishes to PyPI. [.github/workflows/release.yml:108-121]()
4.  **GitHub Release**: Automatically creates a GitHub Release entry via `scripts/create_release.py`. [.github/workflows/release.yml:122-127]()

Sources: [.github/workflows/nightly.yml:1-196](), [.github/workflows/release.yml:1-138]()

## Validation and Quality Checks

### CODEOWNERS
The `.github/CODEOWNERS` file specifies individuals or teams responsible for reviewing code in certain parts of the repository. For example, changes to `lib/pyproject.toml`, `scripts/audit_frontend_licenses.py`, and the entire `.github/` directory (with an exception for `.github/instructions/`) require review from `@streamlit/open-source-release-team`. This ensures critical parts of the codebase and CI/CD infrastructure are reviewed by knowledgeable personnel.
Sources: [.github/CODEOWNERS:1-21]()

### Dependabot
Dependabot is configured to automatically create pull requests for dependency updates.
-   **Frontend (`npm`)**: Checks `frontend/package.json` daily, with a limit of 8 open PRs and a 5-day cooldown. It groups related dependencies (e.g., `deck-gl`, `vega`, `eslint`) and ignores specific versions of packages like `iframe-resizer`, `mapbox-gl`, `react`, and `katex` due to licensing or compatibility issues. [.github/dependabot.yml:5-125]()
-   **Python (`uv`)**: Checks the root `uv` dependencies daily, with a limit of 8 open PRs and a 4-day cooldown. It excludes `lib/pyproject.toml` as its updates are handled by a separate job. It ignores specific versions of `numpy`, `pytest`, and `pandas-stubs` due to Python version compatibility or breaking changes. It also groups Python dependencies for better management (e.g., `python-typing`, `python-playwright`). [.github/dependabot.yml:129-192]()

Sources: [.github/dependabot.yml:1-192]()

### Label Requirements
The `require-labels.yml` workflow ensures PRs are correctly categorized. It checks for:
-   Exactly one `change:*` label (e.g., `change:feature`, `change:bugfix`). [.github/workflows/require-labels.yml:25-29]()
-   Exactly one `impact:*` label (e.g., `impact:users`). [.github/workflows/require-labels.yml:30-34]()
-   Absence of `do-not-merge`. [.github/workflows/require-labels.yml:20-24]()
Sources: [.github/workflows/require-labels.yml:7-89]()

### AI PR Review
The `ai-pr-review.yml` workflow uses the Cursor CLI to perform automated code reviews. It can be triggered manually or by `ai-review` / `ai-final-review` labels. It supports running multiple AI models (e.g., `gpt-5.6-terra-xhigh`, `claude-opus-5-thinking-medium`, `cursor-grok-4.6-xhigh`) in parallel, with the last model in the list serving as the "judge" to consolidate feedback into a single PR comment. The workflow checks for the `CURSOR_API_KEY` secret and fetches PR details to checkout the correct code.
Sources: [.github/workflows/ai-pr-review.yml:1-166]()

### CodeQL Analysis
The `codeql-analysis.yml` workflow performs static code analysis using GitHub's CodeQL. It runs on pushes to `develop`, pull requests targeting `develop`, and on a weekly schedule. It analyzes both `javascript` and `python` codebases for security vulnerabilities and bugs, using a custom configuration file `.github/codeql-config.yml`.
Sources: [.github/workflows/codeql-analysis.yml:1-42]()

### Component Template E2E
The `component-template-e2e-tests.yml` workflow ensures that changes to the core Streamlit library do not break the `streamlit/component-template`. It builds a local wheel, installs it into the template, and runs the template's own E2E tests. [.github/workflows/playwright-custom-components.yml:15-71]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-packaged-components.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-packaged-components.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-state-sync.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-state-sync.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-theme-css-variables.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-theme-css-variables.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-troubleshooting.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-troubleshooting.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/cli.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/cli.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/code-organization.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/code-organization.md)
- [lib/streamlit/__main__.py](lib/streamlit/__main__.py)
- [lib/streamlit/config_option.py](lib/streamlit/config_option.py)
- [lib/streamlit/config_util.py](lib/streamlit/config_util.py)
- [lib/streamlit/runtime/credentials.py](lib/streamlit/runtime/credentials.py)
- [lib/streamlit/web/bootstrap.py](lib/streamlit/web/bootstrap.py)
- [lib/streamlit/web/cli.py](lib/streamlit/web/cli.py)
- [lib/tests/streamlit/config_option_test.py](lib/tests/streamlit/config_option_test.py)
- [lib/tests/streamlit/config_util_test.py](lib/tests/streamlit/config_util_test.py)
- [lib/tests/streamlit/runtime/credentials_test.py](lib/tests/streamlit/runtime/credentials_test.py)
- [lib/tests/streamlit/web/bootstrap_test.py](lib/tests/streamlit/web/bootstrap_test.py)
- [lib/tests/streamlit/web/cli_test.py](lib/tests/streamlit/web/cli_test.py)

</details>



The Streamlit CLI provides the primary interface for running Streamlit applications and managing configuration. Implemented using the `click` library, the CLI handles command parsing, configuration option injection, file validation, and application bootstrapping. For configuration system details, see the Configuration System page.

## Entry Points

Streamlit can be invoked in two ways, both resulting in identical behavior:

**Direct binary execution:**
```bash
streamlit run my_app.py
```

**Module execution:**
```bash
python -m streamlit run my_app.py
```

The module execution path is handled by `lib/streamlit/__main__.py`, which calls `main(prog_name="streamlit")` to normalize the program name regardless of invocation method. This ensures consistent command paths in error messages and help text.

Sources: [lib/streamlit/__main__.py:15-20](), [lib/streamlit/web/cli.py:130-151]()

## CLI Command Hierarchy

The CLI is structured as a nested tree of Click groups and commands.

**CLI Command Structure Diagram**
```mermaid
graph TB
    Main["main()<br/>@click.group"]
    
    Run["run<br/>Run Python script"]
    Hello["hello<br/>Run demo app"]
    Help["help<br/>Show help"]
    Version["version<br/>Show version"]
    Docs["docs<br/>Open docs in browser"]
    Init["init<br/>Initialize project"]
    Skills["skills<br/>Install AI-agent skills"]
    
    ConfigGroup["config<br/>@click.group"]
    ConfigShow["show<br/>Display config"]
    
    CacheGroup["cache<br/>@click.group"]
    CacheClear["clear<br/>Clear caches"]
    
    ActivateGroup["activate<br/>@click.group"]
    ActivateReset["reset<br/>Reset credentials"]
    
    TestGroup["test<br/>@click.group<br/>(hidden)"]
    TestProgName["prog_name<br/>Assert program name"]
    
    Main --> Run
    Main --> Hello
    Main --> Help
    Main --> Version
    Main --> Docs
    Main --> Init
    Main --> Skills
    Main --> ConfigGroup
    Main --> CacheGroup
    Main --> ActivateGroup
    Main --> TestGroup
    
    ConfigGroup --> ConfigShow
    CacheGroup --> CacheClear
    ActivateGroup --> ActivateReset
    TestGroup --> TestProgName
```

Sources: [lib/streamlit/web/cli.py:130-448]()

## Configuration Options System

The `configurator_options` decorator dynamically generates CLI flags from the configuration system's `ConfigOption` template. This ensures CLI options stay synchronized with available configuration options defined in `streamlit.config`.

### configurator_options Decorator

The decorator iterates through `_config._config_options_template` in reverse order and converts each `ConfigOption` to a Click option.

**Configuration to Click Conversion Flow**
```mermaid
graph LR
    Template["_config_options_template<br/>Dict[str, ConfigOption]"]
    Decorator["@configurator_options<br/>decorator function"]
    Convert["_convert_config_option_to_click_option()<br/>Converts ConfigOption to dict"]
    CheckSensitive{"Is sensitive?"}
    SensitiveCallback["_make_sensitive_option_callback()<br/>Returns callback that exits"]
    StandardOption["Standard Click option<br/>show_envvar=True"]
    SensitiveOption["Sensitive Click option<br/>expose_value=False, hidden=True"]
    ApplyClick["Apply @click.option<br/>to function"]
    
    Template --> Decorator
    Decorator --> Convert
    Convert --> CheckSensitive
    CheckSensitive -->|Yes| SensitiveCallback
    CheckSensitive -->|No| StandardOption
    SensitiveCallback --> SensitiveOption
    SensitiveOption --> ApplyClick
    StandardOption --> ApplyClick
```

Sources: [lib/streamlit/web/cli.py:44-113]()

### ConfigOption to Click Option Mapping

The `_convert_config_option_to_click_option()` function transforms a `ConfigOption` into a dictionary suitable for `click.option`:

| ConfigOption Property | Click Option Property | Example Transformation |
|----------------------|----------------------|------------------------|
| `key` | `option` (with `--` prefix) | `"server.port"` → `"--server.port"` |
| `key` | `param` (dots to underscores) | `"server.port"` → `"server_port"` |
| `description` | `help` | Combined with deprecation text if applicable |
| `type` | `type` | `int`, `str`, `bool`, etc. |
| `env_var` | `envvar` | `"STREAMLIT_SERVER_PORT"` |
| `multiple` | `multiple` | `True` for options like `secrets.files` |

Sensitive options (e.g., `mapbox.token`, `server.cookieSecret`) are handled with `expose_value=False` and `hidden=True` to prevent accidental leakage in logs or help text. If a user attempts to set a sensitive option via CLI, a callback returned by `_make_sensitive_option_callback` will exit with an error.

Sources: [lib/streamlit/web/cli.py:44-113](), [lib/streamlit/config_option.py:101-315]()

### Environment Variable Support

Each configuration option has a corresponding environment variable. The naming convention is handled within the `ConfigOption` class:
1. Convert key to snake_case.
2. Prepend `STREAMLIT_`.
3. Convert to uppercase.

Example: `server.port` → `STREAMLIT_SERVER_PORT`.

Sources: [lib/streamlit/config_option.py:310-314]()

## Main Commands

For detailed information on specific CLI commands, see [CLI Commands & Entrypoints](#13.1).

### streamlit run

The primary command for executing Streamlit applications. It accepts a target script path, directory, or URL.

**Signature:**
```python
@main.command("run")
@configurator_options
@click.argument("target", default="streamlit_app.py", envvar="STREAMLIT_RUN_TARGET")
@click.argument("args", nargs=-1)
def main_run(target: str, args: list[str] | None = None, **kwargs: Any) -> None:
```

**Target Resolution Logic**
```mermaid
graph TD
    Target["Target argument"]
    IsURL{"is_url(target)?"}
    IsDir{"path.is_dir()?"}
    CheckExt["_check_extension_or_raise()"]
    CheckExists{"path.exists()?"}
    
    DownloadURL["Download to temp file"]
    AppendStreamlitApp["Append 'streamlit_app.py'"]
    
    MainRun["_main_run()"]
    Error["Raise BadParameter"]
    
    Target --> IsURL
    IsURL -->|Yes| CheckExt
    CheckExt --> DownloadURL
    DownloadURL --> MainRun
    
    IsURL -->|No| IsDir
    IsDir -->|Yes| AppendStreamlitApp
    AppendStreamlitApp --> CheckExists
    IsDir -->|No| CheckExt
    CheckExt --> CheckExists
    CheckExists -->|Yes| MainRun
    CheckExists -->|No| Error
```

**File Validation:**
- **Extensions:** Accepted extensions are defined as `("py", "py3")`. The `_check_extension_or_raise()` function validates the extension and provides specific error messages for common mistakes like `.doc`.
- **URLs:** If the target is a URL, `url_util.is_url()` validates the scheme. GitHub blob URLs are converted to raw URLs via `url_util.process_gitblob_url()`. The file is downloaded to a `TemporaryDirectory` before execution.

**Bootstrap Process:**
The `_main_run()` function orchestrates application startup by calling into the `bootstrap` module. For details on the server startup sequence, see [Bootstrap & Skills CLI](#13.2).

```mermaid
sequenceDiagram
    participant CLI as _main_run()
    participant Config as _config
    participant Bootstrap as bootstrap
    participant Credentials as check_credentials()
    participant Server as bootstrap.run()
    
    CLI->>Config: Set _main_script_path
    CLI->>Bootstrap: load_config_options(flag_options)
    Note over Bootstrap: Parses TOML files, env vars, CLI flags
    CLI->>Credentials: check_credentials()
    alt Headless mode or no email prompt
        Credentials->>Credentials: Print telemetry message
    else Interactive mode
        Credentials->>Credentials: Prompt for email activation
    end
    CLI->>Server: bootstrap.run(file, is_hello, args, flag_options)
    Note over Server: Starts Tornado server, Runtime singleton
```

Sources: [lib/streamlit/web/cli.py:198-309](), [lib/streamlit/web/cli.py:254-267]()

### streamlit hello

Runs the built-in demonstration application. It resolves the path to `streamlit.hello.streamlit_app` and delegates to `_main_run()`.

Sources: [lib/streamlit/web/cli.py:188-196]()

### streamlit config show

Displays all configuration options with their current values, defaults, and descriptions. It uses `_config.show_config()` which formats the output for the terminal, including source information (e.g., whether a value came from a TOML file or an environment variable).

Sources: [lib/streamlit/web/cli.py:343-351](), [lib/streamlit/config_util.py:66-189]()

### streamlit cache clear

Clears both `@st.cache_data` and `@st.cache_resource` caches. Since the full runtime is not initialized, it creates a `cache_storage_manager` to clear disk-based caches and calls `cache_resource.clear()` for in-memory caches.

Sources: [lib/streamlit/web/cli.py:320-332]()

### streamlit skills

This command is used to install AI-agent skills, which help AI coding assistants build Streamlit applications. It supports project-specific installations (default) or global installations (`--global`). For more details on the skills installation flow, see [Bootstrap & Skills CLI](#13.2).

Sources: [lib/streamlit/.agents/skills/developing-with-streamlit/references/cli.md:154-171]()

## Credentials and Activation System

### Credentials Singleton

The `Credentials` class manages the user's activation state. It stores credentials in `~/.streamlit/credentials.toml` (resolved via `file_util.get_streamlit_file_path`).

Sources: [lib/streamlit/runtime/credentials.py:114-138]()

### check_credentials() Flow

Called during `streamlit run` to ensure the user has seen the telemetry notice or activated their installation.

**Activation Logic**
```mermaid
graph TD
    CheckCreds["check_credentials()"]
    FileExists{"Credential<br/>file exists?"}
    Headless{"server.headless<br/>== True?"}
    ShowPrompt{"server.showEmailPrompt<br/>== True?"}
    
    PrintTelemetry["Print telemetry message"]
    CheckActivated["_check_activated()"]
    AutoResolve["Load or activate<br/>auto_resolve=True"]
    
    Return["Return"]
    
    CheckCreds --> FileExists
    FileExists -->|No| Headless
    Headless -->|Yes| PrintTelemetry
    Headless -->|No| ShowPrompt
    ShowPrompt -->|No| PrintTelemetry
    ShowPrompt -->|Yes| CheckActivated
    PrintTelemetry --> Return
    CheckActivated --> AutoResolve
    
    FileExists -->|Yes| CheckActivated
    AutoResolve --> Return
```

In headless mode or when `server.showEmailPrompt` is false, Streamlit skips the interactive prompt and simply prints the telemetry collection notice.

Sources: [lib/streamlit/runtime/credentials.py:337-355](), [lib/streamlit/runtime/credentials.py:64-66]()

## Command-Line Utilities

### _get_command_line_as_string()

Reconstructs the full command line string from the `click` context. This is used for internal logging. It explicitly blocks the unsupported invocation path `python -m streamlit.cli`.

Sources: [lib/streamlit/web/cli.py:269-284]()

### Help and Version Commands

The `help` and `version` commands are implemented by modifying `sys.argv` and re-invoking the main Click group, delegating to Click's built-in flag handling.

Sources: [lib/streamlit/web/cli.py:153-176]()

## Testing Infrastructure

The CLI includes a hidden `test` command group used for regression testing. For example, `streamlit test prog_name` asserts that the program name is correctly identified as `streamlit test` rather than the underlying python module path.

Sources: [lib/streamlit/web/cli.py:373-403]()

---

# Page: CLI Commands & Entrypoints

# CLI Commands & Entrypoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/discovering-make-commands/SKILL.md](.claude/skills/discovering-make-commands/SKILL.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-packaged-components.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-packaged-components.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-state-sync.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-state-sync.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-theme-css-variables.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-theme-css-variables.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-troubleshooting.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-troubleshooting.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/cli.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/cli.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/code-organization.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/code-organization.md)
- [lib/streamlit/__main__.py](lib/streamlit/__main__.py)
- [lib/streamlit/config_option.py](lib/streamlit/config_option.py)
- [lib/streamlit/config_util.py](lib/streamlit/config_util.py)
- [lib/streamlit/emojis.py](lib/streamlit/emojis.py)
- [lib/streamlit/runtime/credentials.py](lib/streamlit/runtime/credentials.py)
- [lib/streamlit/version.py](lib/streamlit/version.py)
- [lib/streamlit/web/bootstrap.py](lib/streamlit/web/bootstrap.py)
- [lib/streamlit/web/cli.py](lib/streamlit/web/cli.py)
- [lib/tests/scripts/__init__.py](lib/tests/scripts/__init__.py)
- [lib/tests/scripts/update_emojis_test.py](lib/tests/scripts/update_emojis_test.py)
- [lib/tests/scripts/update_name_test.py](lib/tests/scripts/update_name_test.py)
- [lib/tests/streamlit/config_option_test.py](lib/tests/streamlit/config_option_test.py)
- [lib/tests/streamlit/config_util_test.py](lib/tests/streamlit/config_util_test.py)
- [lib/tests/streamlit/runtime/credentials_test.py](lib/tests/streamlit/runtime/credentials_test.py)
- [lib/tests/streamlit/web/bootstrap_test.py](lib/tests/streamlit/web/bootstrap_test.py)
- [lib/tests/streamlit/web/cli_test.py](lib/tests/streamlit/web/cli_test.py)
- [scripts/cli_regression_tests.py](scripts/cli_regression_tests.py)
- [scripts/cli_smoke_tests.py](scripts/cli_smoke_tests.py)
- [scripts/create_release.py](scripts/create_release.py)
- [scripts/get_release_branch.py](scripts/get_release_branch.py)
- [scripts/pypi_nightly_create_tag.py](scripts/pypi_nightly_create_tag.py)
- [scripts/slack_notifications.py](scripts/slack_notifications.py)
- [scripts/update_e2e_snapshots.py](scripts/update_e2e_snapshots.py)
- [scripts/update_emojis.py](scripts/update_emojis.py)
- [scripts/update_material_icon_font_and_names.py](scripts/update_material_icon_font_and_names.py)
- [scripts/update_name.py](scripts/update_name.py)
- [scripts/update_version.py](scripts/update_version.py)

</details>



This page details the Command Line Interface (CLI) commands available in Streamlit, their entrypoints, and how they are implemented. It covers the `streamlit run`, `streamlit hello`, `streamlit config`, and `streamlit cache` commands, the role of `__main__.py`, the dynamic generation of CLI options via `configurator_options`, and the testing infrastructure for CLI commands.

## CLI Entrypoints

The primary entrypoint for the Streamlit CLI is `lib/streamlit/__main__.py` [lib/streamlit/__main__.py:1-20](). When `python -m streamlit` is executed, this file calls `streamlit.web.cli.main()` [lib/streamlit/__main__.py:15](), ensuring that the `prog_name` is consistently set to "streamlit" regardless of how the CLI is invoked.

The `streamlit.web.cli.main()` function [lib/streamlit/web/cli.py:131]() is a `click.group` that serves as the root for all Streamlit CLI commands. It handles global options like `--log_level` and `--version`.

### CLI Command Structure

Streamlit's CLI commands are built using the `click` library. Each subcommand is decorated with `@main.command()`.

**Diagram: Streamlit CLI Command Flow**
```mermaid
graph TD
    A[User executes `streamlit <command>` or `python -m streamlit <command>`] --> B{lib/streamlit/__main__.py};
    B --> C[streamlit.web.cli.main() (click.group)];
    C -- Global options (e.g., --log_level, --version) --> D[Configures logging and version display];
    C -- Subcommands --> E{Command Dispatch};
    E -- `run` --> F[streamlit.web.cli.main_run()];
    E -- `hello` --> G[streamlit.web.cli.main_hello()];
    E -- `config` --> H[streamlit.web.cli.main_config()];
    E -- `cache` --> I[streamlit.web.cli.main_cache()];
    E -- `help` --> J[streamlit.web.cli.help()];
    E -- `version` --> K[streamlit.web.cli.main_version()];
```
Sources:
- [lib/streamlit/__main__.py:1-20]()
- [lib/streamlit/web/cli.py:131-153]()
- [lib/streamlit/web/cli.py:155-164]()
- [lib/streamlit/web/cli.py:166-178]()

## Core CLI Commands

### `streamlit run`

The `streamlit run` command is used to execute a Streamlit application. It takes a script path or URL as an argument.

- **Script Resolution**:
    - If no file argument is provided, it attempts to run `streamlit_app.py` in the current directory [lib/tests/streamlit/web/cli_test.py:77-90]().
    - If a directory is provided, it looks for `streamlit_app.py` within that directory [lib/tests/streamlit/web/cli_test.py:115-128]().
    - It validates the file extension, only allowing `.py` and `.py3` files [lib/streamlit/web/cli.py:40-40](), and will fail for unsupported extensions like `.doc` [lib/tests/streamlit/web/cli_test.py:143-149]().
    - It can also fetch and run scripts from a URL, temporarily downloading them [lib/streamlit/web/cli.py:117-129](), [lib/tests/streamlit/web/cli_test.py:151-167]().
- **Execution Flow**:
    1. The `main_run` function [lib/streamlit/web/cli.py:200]() is invoked.
    2. It resolves the script path and handles remote URLs by downloading the script to a temporary directory [lib/streamlit/web/cli.py:209-220]().
    3. It loads configuration options [lib/streamlit/web/cli.py:222]().
    4. It prepares the environment, including fixing `sys.path` and `sys.argv` for the script [lib/streamlit/web/bootstrap.py:67-73](), [lib/streamlit/web/bootstrap.py:163-169]().
    5. It initializes the `Credentials` singleton and checks for activation [lib/streamlit/web/cli.py:223](), [lib/streamlit/runtime/credentials.py:178-190]().
    6. It starts the Streamlit server via `bootstrap.run()` [lib/streamlit/web/cli.py:224](). The server runs in an asyncio event loop, potentially using `uvloop` for performance [lib/streamlit/web/bootstrap.py:124-160]().
    7. Upon server start, it prints the application URL and potentially a welcome message [lib/streamlit/web/bootstrap.py:172-174]().

Sources:
- [lib/streamlit/web/cli.py:40-40]()
- [lib/streamlit/web/cli.py:117-129]()
- [lib/streamlit/web/cli.py:200]()
- [lib/streamlit/web/cli.py:209-220]()
- [lib/streamlit/web/cli.py:222]()
- [lib/streamlit/web/cli.py:223]()
- [lib/streamlit/web/cli.py:224]()
- [lib/streamlit/web/bootstrap.py:67-73]()
- [lib/streamlit/web/bootstrap.py:124-160]()
- [lib/streamlit/web/bootstrap.py:163-169]()
- [lib/streamlit/web/bootstrap.py:172-174]()
- [lib/streamlit/runtime/credentials.py:178-190]()
- [lib/tests/streamlit/web/cli_test.py:77-90]()
- [lib/tests/streamlit/web/cli_test.py:115-128]()
- [lib/tests/streamlit/web/cli_test.py:143-149]()
- [lib/tests/streamlit/web/cli_test.py:151-167]()

### `streamlit hello`

The `streamlit hello` command runs the Streamlit "Hello" demo application. This command is a special case of `streamlit run` that points to an internal demo script.

- It calls `main_hello()` [lib/streamlit/web/cli.py:230](), which in turn calls `_main_run()` with the path to the `hello.py` script [lib/streamlit/web/cli.py:233]().
- The `_print_url` function in `bootstrap.py` [lib/streamlit/web/bootstrap.py:174]() detects if `hello.py` is running and prints a specific welcome message [lib/tests/streamlit/web/bootstrap_test.py:62-66]().

Sources:
- [lib/streamlit/web/cli.py:230]()
- [lib/streamlit/web/cli.py:233]()
- [lib/streamlit/web/bootstrap.py:174]()
- [lib/tests/streamlit/web/bootstrap_test.py:62-66]()

### `streamlit config`

The `streamlit config` command allows users to inspect and manage Streamlit's configuration.

- **`streamlit config show`**: Displays the current configuration, including default values and values set in `config.toml` files or environment variables. It uses `config_util.show_config()` [lib/streamlit/config_util.py:91]() to format and print the configuration options. Sensitive options are hidden [lib/tests/streamlit/config_util_test.py:146-158]().
- **`streamlit config show_toml`**: Prints the configuration in TOML format.
- **`streamlit config unset`**: Removes a configuration option from the user's global `config.toml` file.

Sources:
- [lib/streamlit/config_util.py:91]()
- [lib/tests/streamlit/config_util_test.py:146-158]()

### `streamlit cache`

The `streamlit cache` command provides utilities for managing Streamlit's caching mechanisms.

- **`streamlit cache clear`**: Clears all cached data and resources. This command calls `caching.clear_cache()` [lib/streamlit/web/cli.py:400]().

Sources:
- [lib/streamlit/web/cli.py:400]()

## Dynamic CLI Options: `configurator_options`

Streamlit's configuration options (defined in `lib/streamlit/config.py`) are dynamically exposed as CLI flags. This is achieved through the `configurator_options` decorator [lib/streamlit/web/cli.py:87]().

- **Mechanism**: The decorator iterates through `_config._config_options_template` [lib/streamlit/web/cli.py:89]() (a dictionary of `ConfigOption` objects [lib/streamlit/config_option.py:57]()) and uses `_convert_config_option_to_click_option()` [lib/streamlit/web/cli.py:45]() to transform each `ConfigOption` into `click.option` arguments.
- **Sensitive Options**: For sensitive configuration options (e.g., API keys), the decorator applies a special callback `_make_sensitive_option_callback()` [lib/streamlit/web/cli.py:69]() that prevents them from being set via CLI flags and exits with an error [lib/streamlit/web/cli.py:75-79]().
- **Environment Variables**: Each dynamically generated CLI option also automatically supports being set via an environment variable, as specified by the `envvar` attribute of `ConfigOption` [lib/streamlit/config_option.py:115]().

**Diagram: Dynamic CLI Option Generation**
```mermaid
graph TD
    A[ConfigOption objects in _config._config_options_template] --> B{configurator_options decorator};
    B -- Iterates over each ConfigOption --> C[streamlit.web.cli._convert_config_option_to_click_option()];
    C -- Transforms ConfigOption attributes --> D[Click.option arguments];
    D -- If ConfigOption.sensitive is True --> E[streamlit.web.cli._make_sensitive_option_callback() applied];
    E -- Prevents CLI setting, raises SystemExit --> F[Error message for sensitive options];
    D -- Otherwise --> G[Click.option with show_envvar=True];
    G --> H[Adds CLI flag and env var support to command];
```
Sources:
- [lib/streamlit/web/cli.py:45]()
- [lib/streamlit/web/cli.py:69]()
- [lib/streamlit/web/cli.py:75-79]()
- [lib/streamlit/web/cli.py:87]()
- [lib/streamlit/web/cli.py:89]()
- [lib/streamlit/config_option.py:57]()
- [lib/streamlit/config_option.py:115]()

## CLI Regression and Smoke Tests

Streamlit includes dedicated test suites to ensure the stability and correctness of its CLI commands.

- **`lib/tests/streamlit/web/cli_test.py`**: Contains unit tests for various CLI functionalities, including:
    - `test_run_no_file_argument_but_default_exists()`: Verifies `streamlit run` behavior when no file is specified but `streamlit_app.py` exists [lib/tests/streamlit/web/cli_test.py:77-90]().
    - `test_run_non_existing_file_argument()`: Checks error handling for non-existent files [lib/tests/streamlit/web/cli_test.py:130-141]().
    - `test_run_not_allowed_file_extension()`: Ensures only allowed file extensions are processed [lib/tests/streamlit/web/cli_test.py:143-149]().
    - `test_run_valid_url()`: Tests running apps from URLs [lib/tests/streamlit/web/cli_test.py:151-167]().
    - Tests for `config` commands, `cache` commands, and dynamic option handling.
- **`scripts/cli_regression_tests.py`**: This script is designed for broader regression testing of the CLI. It likely executes various `streamlit` commands and asserts their output or behavior.
- **`scripts/cli_smoke_tests.py`**: These are quick, high-level tests to ensure the most critical CLI functionalities are working after a build or deployment.

Sources:
- [lib/tests/streamlit/web/cli_test.py:77-90]()
- [lib/tests/streamlit/web/cli_test.py:130-141]()
- [lib/tests/streamlit/web/cli_test.py:143-149]()
- [lib/tests/streamlit/web/cli_test.py:151-167]()
- `scripts/cli_regression_tests.py`
- `scripts/cli_smoke_tests.py`

---

# Page: Bootstrap & Skills CLI

# Bootstrap & Skills CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/app/src/components/SkillsNudgeToast/skillsNudge.test.ts](frontend/app/src/components/SkillsNudgeToast/skillsNudge.test.ts)
- [frontend/app/src/components/SkillsNudgeToast/skillsNudge.ts](frontend/app/src/components/SkillsNudgeToast/skillsNudge.ts)
- [frontend/lib/src/BackendOperationClient.test.ts](frontend/lib/src/BackendOperationClient.test.ts)
- [frontend/lib/src/BackendOperationClient.ts](frontend/lib/src/BackendOperationClient.ts)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-packaged-components.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-packaged-components.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-state-sync.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-state-sync.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-theme-css-variables.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-theme-css-variables.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-troubleshooting.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-troubleshooting.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/cli.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/cli.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/code-organization.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/code-organization.md)
- [lib/streamlit/config_option.py](lib/streamlit/config_option.py)
- [lib/streamlit/config_util.py](lib/streamlit/config_util.py)
- [lib/streamlit/runtime/backend_operation_handler.py](lib/streamlit/runtime/backend_operation_handler.py)
- [lib/streamlit/runtime/credentials.py](lib/streamlit/runtime/credentials.py)
- [lib/streamlit/web/bootstrap.py](lib/streamlit/web/bootstrap.py)
- [lib/streamlit/web/cli.py](lib/streamlit/web/cli.py)
- [lib/streamlit/web/skills.py](lib/streamlit/web/skills.py)
- [lib/tests/streamlit/config_option_test.py](lib/tests/streamlit/config_option_test.py)
- [lib/tests/streamlit/config_util_test.py](lib/tests/streamlit/config_util_test.py)
- [lib/tests/streamlit/runtime/backend_operation_handler_test.py](lib/tests/streamlit/runtime/backend_operation_handler_test.py)
- [lib/tests/streamlit/runtime/credentials_test.py](lib/tests/streamlit/runtime/credentials_test.py)
- [lib/tests/streamlit/web/bootstrap_test.py](lib/tests/streamlit/web/bootstrap_test.py)
- [lib/tests/streamlit/web/cli_test.py](lib/tests/streamlit/web/cli_test.py)
- [lib/tests/streamlit/web/skills_test.py](lib/tests/streamlit/web/skills_test.py)
- [specs/2026-05-11-streamlit-skills-cli/product-spec.md](specs/2026-05-11-streamlit-skills-cli/product-spec.md)

</details>



This page details the Streamlit server startup sequence, including credential and activation hooks, signal handling, and the `streamlit skills` installation flow. It covers the `bootstrap.py` module's role in initializing the server and the `streamlit skills` CLI command's functionality for managing agent skills.

## Server Startup Sequence

The Streamlit server startup is orchestrated by `lib/streamlit/web/bootstrap.py`(). This module handles essential setup tasks before the main server loop begins.

### Signal Handling

The `_set_up_signal_handler` function [lib/streamlit/web/bootstrap.py:41-64]() configures signal handlers for graceful shutdown. It catches `SIGTERM`, `SIGINT`, `SIGBREAK` (on Windows), and `SIGQUIT` (on non-Windows systems). When a signal is received, it attempts to stop the server by calling `server.stop()`. If an `asyncio` event loop is running, the `server.stop()` call is deferred to `loop.call_soon_threadsafe()` to prevent `RuntimeError` due to reentrant calls during buffered console writes.

```mermaid
graph TD
    A[Start Streamlit Server] --> B{Signal Received?};
    B -- Yes --> C{Asyncio Loop Running?};
    C -- Yes --> D[Call server.stop() threadsafe];
    C -- No --> E[Call server.stop() directly];
    D --> F[Server Shutdown];
    E --> F;
    B -- No --> G[Continue Server Operation];
```
Sources:
- [lib/streamlit/web/bootstrap.py:41-64]()

### `sys.path` and `sys.argv` Fixes

Before executing the user's script, `bootstrap.py` modifies `sys.path` and `sys.argv` to ensure the script runs in the expected environment.
- `_fix_sys_path(main_script_path)` [lib/streamlit/web/bootstrap.py:67-73]() adds the directory containing the main script to `sys.path`. This is necessary because Streamlit executes the script itself, bypassing Python's default behavior of adding the script's directory to `sys.path`.
- `_fix_sys_argv(main_script_path, args)` [lib/streamlit/web/bootstrap.py:163-170]() adjusts `sys.argv` to contain only the main script path and its arguments, excluding Streamlit's own CLI arguments. This ensures that the user's script receives `sys.argv` as if it were executed directly.

Sources:
- [lib/streamlit/web/bootstrap.py:67-73]()
- [lib/streamlit/web/bootstrap.py:163-170]()

### `uvloop` Integration

Streamlit attempts to use `uvloop` for its event loop when available to improve performance.
- `_get_uvloop_loop_factory()` [lib/streamlit/web/bootstrap.py:76-92]() checks for `uvloop` and returns its `new_event_loop` factory if found and callable, skipping Windows due to compatibility.
- `_try_install_uvloop()` [lib/streamlit/web/bootstrap.py:94-122]() acts as a fallback for Python 3.10 or older `uvloop` versions, attempting to install `uvloop` using `uvloop.install()`.
- `_run_server_loop(main)` [lib/streamlit/web/bootstrap.py:124-161]() orchestrates the event loop creation. For Python 3.11+ with a compatible `uvloop`, it uses `asyncio.Runner` with `uvloop.new_event_loop`. Otherwise, it falls back to `_try_install_uvloop()` and then `asyncio.run()`.

```mermaid
graph TD
    A[Call _run_server_loop(main)] --> B{uvloop available & Python 3.11+?};
    B -- Yes --> C[Attempt to create uvloop via new_event_loop()];
    C -- Success --> D[Run main coroutine with asyncio.Runner(loop_factory=uvloop)];
    C -- Failure --> E[Log warning, Fallback to default loop];
    B -- No --> F[Call _try_install_uvloop()];
    F --> G[Run main coroutine with asyncio.run()];
    E --> G;
```
Sources:
- [lib/streamlit/web/bootstrap.py:76-92]()
- [lib/streamlit/web/bootstrap.py:94-122]()
- [lib/streamlit/web/bootstrap.py:124-161]()

### Server Start Hooks

The `_on_server_start(server)` function [lib/streamlit/web/bootstrap.py:172-177]() is called once the server has started. It performs several post-startup actions:
- Calls `prepare_streamlit_environment(server.main_script_path)` [lib/streamlit/web/bootstrap.py:173]() to set up the environment.
- Prints the server URL using `_print_url(server.is_running_hello)` [lib/streamlit/web/bootstrap.py:174](). This function determines the appropriate URLs (local, network, external) based on configuration options like `browser.serverAddress` and `server.headless` [lib/tests/streamlit/web/bootstrap_test.py:94-117](). It also respects `logger.hideWelcomeMessage` [lib/tests/streamlit/web/bootstrap_test.py:69-74]().
- Optionally prints a skills recommendation using `_maybe_print_skills_recommendation()` [lib/streamlit/web/bootstrap.py:175]().
- Reports watchdog availability using `report_watchdog_availability()` [lib/streamlit/web/bootstrap.py:176]().
- Optionally opens the browser if `server.headless` is not set [lib/streamlit/web/bootstrap.py:178-184]().

Sources:
- [lib/streamlit/web/bootstrap.py:172-177]()
- [lib/streamlit/web/bootstrap.py:173]()
- [lib/streamlit/web/bootstrap.py:174]()
- [lib/tests/streamlit/web/bootstrap_test.py:94-117]()
- [lib/tests/streamlit/web/bootstrap_test.py:69-74]()
- [lib/streamlit/web/bootstrap.py:175]()
- [lib/streamlit/web/bootstrap.py:176]()
- [lib/streamlit/web/bootstrap.py:178-184]()

## Credentials and Activation

The `streamlit` CLI includes commands for managing user credentials and activation. The `Credentials` class [lib/streamlit/runtime/credentials.py:114-115]() is a singleton responsible for loading, saving, and managing user activation information, primarily their email.

### `Credentials` Class

- **Singleton Pattern**: `Credentials.get_current()` [lib/streamlit/runtime/credentials.py:120-126]() ensures only one instance of `Credentials` exists.
- **Initialization**: The constructor `__init__` [lib/streamlit/runtime/credentials.py:128-138]() sets up the path to the credentials file (`~/.streamlit/config.toml` or `%userprofile%/.streamlit/config.toml` on Windows [lib/streamlit/runtime/credentials.py:32-35]()) and initializes `self.activation` to `None`.
- **Loading Credentials**: `load(auto_resolve=False)` [lib/streamlit/runtime/credentials.py:142-177]() reads the `config.toml` file. If the file is not found and `auto_resolve` is `True`, it attempts to activate the user. If loading fails, it raises a `RuntimeError`.
- **Activation**: `activate(show_instructions=True)` [lib/streamlit/runtime/credentials.py:218-260]() prompts the user for their email address using `email_prompt()` [lib/streamlit/runtime/credentials.py:44-61](). It then saves the email to `config.toml` and optionally sends it for metrics via `_send_email()` [lib/streamlit/runtime/credentials.py:69-112]().
- **Resetting Credentials**: `reset()` [lib/streamlit/runtime/credentials.py:192-206]() removes the credentials file, effectively deactivating the user.
- **Checking Activation**: `_check_activated(auto_resolve=True)` [lib/streamlit/runtime/credentials.py:178-190]() is used by `streamlit run` to ensure the user is activated. If not, it attempts to load/activate or exits.

```mermaid
classDiagram
    class Credentials {
        -_singleton: Credentials | None
        +activation: _Activation | None
        -_conf_file: str
        +get_current() Credentials
        +__init__()
        +load(auto_resolve: bool)
        +activate(show_instructions: bool)
        +reset()
        -_check_activated(auto_resolve: bool)
    }
    class _Activation {
        +email: str | None
        +is_valid: bool
    }
    Credentials --> _Activation : contains
```
Sources:
- [lib/streamlit/runtime/credentials.py:114-115]()
- [lib/streamlit/runtime/credentials.py:120-126]()
- [lib/streamlit/runtime/credentials.py:128-138]()
- [lib/streamlit/runtime/credentials.py:32-35]()
- [lib/streamlit/runtime/credentials.py:142-177]()
- [lib/streamlit/runtime/credentials.py:218-260]()
- [lib/streamlit/runtime/credentials.py:44-61]()
- [lib/streamlit/runtime/credentials.py:69-112]()
- [lib/streamlit/runtime/credentials.py:192-206]()
- [lib/streamlit/runtime/credentials.py:178-190]()

### `configurator_options` Decorator

The `configurator_options` decorator [lib/streamlit/web/cli.py:87-114]() dynamically adds Streamlit configuration options as CLI flags to `click` commands.
- It iterates through `_config._config_options_template` [lib/streamlit/web/cli.py:89]().
- For each `ConfigOption`, it converts it into `click` option arguments using `_convert_config_option_to_click_option()` [lib/streamlit/web/cli.py:45-66]().
- **Sensitive Options**: If a `ConfigOption` is marked `sensitive=True` [lib/streamlit/config_option.py:139](), `_make_sensitive_option_callback()` [lib/streamlit/web/cli.py:69-82]() is used to prevent setting it via CLI flags, forcing users to use config files or environment variables. This is tested in `lib/tests/streamlit/web/cli_test.py` [lib/tests/streamlit/web/cli_test.py:45-47]().

Sources:
- [lib/streamlit/web/cli.py:87-114]()
- [lib/streamlit/web/cli.py:89]()
- [lib/streamlit/web/cli.py:45-66]()
- [lib/streamlit/config_option.py:139]()
- [lib/streamlit/web/cli.py:69-82]()
- [lib/tests/streamlit/web/cli_test.py:45-47]()

## Streamlit Skills CLI

The `streamlit skills` CLI command, implemented in `lib/streamlit/web/skills.py`(), manages the installation and discovery of "skills" for Streamlit agents. Skills are essentially directories containing `SKILL.md` files and potentially other assets.

### Skill Installation Flow

The `skills install` command attempts to install skills into a user's project directory or a global location.

```mermaid
graph TD
    A[streamlit skills install] --> B{Determine target directories};
    B --> C{Discover bundled skills};
    C --> D{Attempt project-level installation (symlinks)};
    D -- Success --> E[Skills installed in project];
    D -- Failure (e.g., symlinks unsupported/denied) --> F{Attempt global installation (copy)};
    F -- Success --> G[Skills installed globally];
    F -- Failure --> H[Report installation error];
    E --> I[Generate .gitignore snippet];
    G --> I;
    I --> J[Display success/failure message];
```

### Key Functions and Concepts

- **`_get_source_skills_dir()`**: Returns the path to the bundled skills directory within the Streamlit package [lib/streamlit/web/skills.py:161-166]().
- **`_discover_skills(source_dir)`**: Scans a directory for subdirectories containing a `SKILL.md` file, identifying them as skills [lib/streamlit/web/skills.py:171-180]().
- **`_get_global_target_dirs()`**: Determines the global installation directories for skills, typically under `~/.streamlit/agents/skills` [lib/streamlit/web/skills.py:200-205]().
- **`_get_project_target_dirs(project_root)`**: Determines project-specific installation directories, typically under `.streamlit/agents/skills` within the project root [lib/streamlit/web/skills.py:210-215]().
- **`_install_skills_project(source_dir, target_dirs, skills_to_install)`**: Attempts to install skills by creating symlinks from the source to the project target directories. This is the preferred method for project-level installations [lib/streamlit/web/skills.py:300-305]().
    - It checks for symlink support and permissions [lib/streamlit/web/skills.py:307-312]().
    - If symlinks fail, it might fall back to global installation, categorizing the reason for fallback (e.g., `symlinks_no_privilege`, `symlinks_unsupported`) [lib/streamlit/web/skills.py:62-66]().
- **`_install_skills_global(source_dir, target_dirs, skills_to_install)`**: Installs skills by copying them to global target directories. This is used as a fallback if project-level symlinking is not possible or fails [lib/streamlit/web/skills.py:370-375]().
- **`classify_write_error(error)`**: Maps `OSError` exceptions during installation to a bounded set of `_InstallFailureReason` codes (e.g., `write_denied`, `write_locked`, `write_no_space`) for telemetry and user feedback [lib/streamlit/web/skills.py:101-114](). This uses `errno` and `winerror` for platform-specific error mapping [lib/streamlit/web/skills.py:71-98]().
- **`InstallError`**: A custom `click.ClickException` that carries a machine-readable `reason` code for installation failures [lib/streamlit/web/skills.py:117-129]().
- **`_generate_gitignore_snippet(...)`**: Creates a `.gitignore` entry for installed skills to prevent them from being committed to version control [lib/streamlit/web/skills.py:132-146]().

Sources:
- [lib/streamlit/web/skills.py]()
- [lib/streamlit/web/skills.py:161-166]()
- [lib/streamlit/web/skills.py:171-180]()
- [lib/streamlit/web/skills.py:200-205]()
- [lib/streamlit/web/skills.py:210-215]()
- [lib/streamlit/web/skills.py:300-305]()
- [lib/streamlit/web/skills.py:307-312]()
- [lib/streamlit/web/skills.py:62-66]()
- [lib/streamlit/web/skills.py:370-375]()
- [lib/streamlit/web/skills.py:101-114]()
- [lib/streamlit/web/skills.py:71-98]()
- [lib/streamlit/web/skills.py:117-129]()
- [lib/streamlit/web/skills.py:132-146]()

### `_InstallResult`

The `_InstallResult` dataclass [lib/streamlit/web/skills.py:149-157]() encapsulates the outcome of a skill installation attempt, tracking:
- `installed`: List of successfully installed skills.
- `up_to_date`: List of skills that were already present and up-to-date.
- `skipped`: List of skills that were skipped due to conflicts (e.g., pre-existing files).
- `failed_global_copies`: List of skills that failed to install globally.

Sources:
- [lib/streamlit/web/skills.py:149-157]()

---

# Page: Logging System

# Logging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[chromium].png](e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[chromium].png)
- [e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[firefox].png](e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[firefox].png)
- [e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[webkit].png](e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_markdown_test/st_markdown-unsafe_allow_html_with_help[webkit].png](e2e_playwright/__snapshots__/linux/st_markdown_test/st_markdown-unsafe_allow_html_with_help[webkit].png)
- [e2e_playwright/theming/custom_theme_test.py](e2e_playwright/theming/custom_theme_test.py)
- [frontend/lib/src/components/elements/Markdown/Markdown.test.tsx](frontend/lib/src/components/elements/Markdown/Markdown.test.tsx)
- [frontend/lib/src/components/elements/Markdown/Markdown.tsx](frontend/lib/src/components/elements/Markdown/Markdown.tsx)
- [frontend/lib/src/theme/utils.test.ts](frontend/lib/src/theme/utils.test.ts)
- [frontend/lib/src/theme/utils.ts](frontend/lib/src/theme/utils.ts)
- [lib/streamlit/__init__.py](lib/streamlit/__init__.py)
- [lib/streamlit/config.py](lib/streamlit/config.py)
- [lib/streamlit/cursor.py](lib/streamlit/cursor.py)
- [lib/streamlit/delta_generator.py](lib/streamlit/delta_generator.py)
- [lib/streamlit/elements/alert.py](lib/streamlit/elements/alert.py)
- [lib/streamlit/elements/heading.py](lib/streamlit/elements/heading.py)
- [lib/streamlit/elements/json.py](lib/streamlit/elements/json.py)
- [lib/streamlit/elements/markdown.py](lib/streamlit/elements/markdown.py)
- [lib/streamlit/elements/progress.py](lib/streamlit/elements/progress.py)
- [lib/streamlit/elements/spinner.py](lib/streamlit/elements/spinner.py)
- [lib/streamlit/elements/text.py](lib/streamlit/elements/text.py)
- [lib/streamlit/elements/write.py](lib/streamlit/elements/write.py)
- [lib/streamlit/logger.py](lib/streamlit/logger.py)
- [lib/streamlit/runtime/app_session.py](lib/streamlit/runtime/app_session.py)
- [lib/streamlit/string_util.py](lib/streamlit/string_util.py)
- [lib/streamlit/type_util.py](lib/streamlit/type_util.py)
- [lib/streamlit/util.py](lib/streamlit/util.py)
- [lib/tests/streamlit/config_test.py](lib/tests/streamlit/config_test.py)
- [lib/tests/streamlit/cursor_test.py](lib/tests/streamlit/cursor_test.py)
- [lib/tests/streamlit/delta_generator_test.py](lib/tests/streamlit/delta_generator_test.py)
- [lib/tests/streamlit/elements/alert_test.py](lib/tests/streamlit/elements/alert_test.py)
- [lib/tests/streamlit/elements/heading_test.py](lib/tests/streamlit/elements/heading_test.py)
- [lib/tests/streamlit/elements/markdown_test.py](lib/tests/streamlit/elements/markdown_test.py)
- [lib/tests/streamlit/elements/progress_test.py](lib/tests/streamlit/elements/progress_test.py)
- [lib/tests/streamlit/logger_test.py](lib/tests/streamlit/logger_test.py)
- [lib/tests/streamlit/proto_compatibility_test.py](lib/tests/streamlit/proto_compatibility_test.py)
- [lib/tests/streamlit/runtime/app_session_test.py](lib/tests/streamlit/runtime/app_session_test.py)
- [lib/tests/streamlit/spinner_test.py](lib/tests/streamlit/spinner_test.py)
- [lib/tests/streamlit/streamlit_test.py](lib/tests/streamlit/streamlit_test.py)
- [lib/tests/streamlit/string_util_test.py](lib/tests/streamlit/string_util_test.py)
- [lib/tests/streamlit/type_util_test.py](lib/tests/streamlit/type_util_test.py)
- [lib/tests/streamlit/util_test.py](lib/tests/streamlit/util_test.py)
- [lib/tests/streamlit/write_test.py](lib/tests/streamlit/write_test.py)
- [proto/streamlit/proto/NewSession.proto](proto/streamlit/proto/NewSession.proto)
- [proto/streamlit/proto/Progress.proto](proto/streamlit/proto/Progress.proto)

</details>



## Purpose and Scope

This document covers Streamlit's centralized logging system, which provides consistent log formatting, level management, and integration with the configuration system across the entire application. The logging system acts as a wrapper around Python's standard `logging` module, maintaining a registry of loggers and ensuring uniform behavior throughout the codebase.

The logging system is primarily defined in `lib/streamlit/logger.py` and provides the infrastructure used by every other module in the Streamlit backend to report status and errors.

## Architecture Overview

Streamlit's logging system centralizes all logging functionality through a single module that manages logger instances, formatting, and integration with external systems like Tornado.

### Core Logging Architecture

```mermaid
graph TB
    subgraph "Logger Registry [lib/streamlit/logger.py]"
        LOGGERS["_loggers: dict[str, logging.Logger]"]
        GLOBAL_LEVEL["_global_log_level: int"]
    end
    
    subgraph "Public API [lib/streamlit/logger.py]"
        GET_LOGGER["get_logger(name: str)"]
        SET_LEVEL["set_log_level(level: str | int)"]
        SETUP_FORMATTER["setup_formatter(logger: logging.Logger)"]
    end
    
    subgraph "Integration Layer"
        CONFIG_SYSTEM["streamlit.config<br/>logger.messageFormat"]
        TORNADO_INIT["init_tornado_logs()"]
        UPDATE_FORMATTER["update_formatter()"]
    end
    
    subgraph "Output Handlers"
        CONSOLE_HANDLER["logging.StreamHandler"]
        DEFAULT_FORMAT["DEFAULT_LOG_MESSAGE"]
    end
    
    GET_LOGGER --> LOGGERS
    GET_LOGGER --> GLOBAL_LEVEL
    GET_LOGGER --> SETUP_FORMATTER
    
    SET_LEVEL --> GLOBAL_LEVEL
    SET_LEVEL --> LOGGERS
    
    SETUP_FORMATTER --> CONFIG_SYSTEM
    SETUP_FORMATTER --> CONSOLE_HANDLER
    SETUP_FORMATTER --> DEFAULT_FORMAT
    
    TORNADO_INIT --> GET_LOGGER
    UPDATE_FORMATTER --> SETUP_FORMATTER
    
    CONFIG_SYSTEM --> UPDATE_FORMATTER
```

Sources: [lib/streamlit/logger.py:23-29](), [lib/streamlit/logger.py:32-58](), [lib/streamlit/logger.py:103-129]()

## Logger Registry and Management

### Logger Factory Function

The `get_logger()` function is the primary entry point for obtaining logger instances. It ensures that loggers are cached in the `_loggers` dictionary and configured with the current global settings.

```mermaid
flowchart TD
    START["get_logger(name) [lib/streamlit/logger.py:103]"]
    CHECK_CACHE{"name in _loggers?"}
    RETURN_CACHED["Return _loggers[name]"]
    CREATE_NEW["Create new logger instance"]
    CHECK_ROOT{"name == 'root'?"}
    STREAMLIT_LOGGER["logging.getLogger('streamlit')"]
    NAMED_LOGGER["logging.getLogger(name)"]
    CONFIGURE["Configure logger:<br/>- setLevel(_global_log_level)<br/>- propagate = False<br/>- setup_formatter(logger)"]
    STORE["_loggers[name] = logger"]
    RETURN_NEW["Return logger"]
    
    START --> CHECK_CACHE
    CHECK_CACHE -->|Yes| RETURN_CACHED
    CHECK_CACHE -->|No| CREATE_NEW
    CREATE_NEW --> CHECK_ROOT
    CHECK_ROOT -->|Yes| STREAMLIT_LOGGER
    NAMED_LOGGER --> CONFIGURE
    STREAMLIT_LOGGER --> CONFIGURE
    CHECK_ROOT -->|No| NAMED_LOGGER
    CONFIGURE --> STORE
    STORE --> RETURN_NEW
```

Sources: [lib/streamlit/logger.py:103-129]()

### Global Log Level Management

The system maintains a `_global_log_level` (defaulting to `logging.INFO`) that applies to all managed loggers. The `set_log_level()` function updates this global state and iterates through all cached loggers in `_loggers` to update their levels dynamically.

| Level String | Numeric Value | Implementation Detail |
|-------------|---------------|-----------------------|
| `"CRITICAL"` | `logging.CRITICAL` | Handled in [lib/streamlit/logger.py:38-39]() |
| `"ERROR"` | `logging.ERROR` | Handled in [lib/streamlit/logger.py:40-41]() |
| `"WARNING"` | `logging.WARNING` | Handled in [lib/streamlit/logger.py:42-43]() |
| `"INFO"` | `logging.INFO` | Handled in [lib/streamlit/logger.py:44-45]() |
| `"DEBUG"` | `logging.DEBUG` | Handled in [lib/streamlit/logger.py:46-47]() |

If an undefined log level is provided, the system logs a critical error and calls `sys.exit(1)`.

Sources: [lib/streamlit/logger.py:29-58]()

## Formatter Configuration and Integration

### Config System Integration

The logging system integrates with Streamlit's configuration system (`streamlit.config`) to allow customizable log message formatting via the `logger.messageFormat` option.

To prevent circular imports and infinite loops during initialization (since the config system itself might need a logger), `setup_formatter` performs a check on `config._config_options`.

```mermaid
sequenceDiagram
    participant Logger as setup_formatter() [lib/streamlit/logger.py:60]
    participant Config as streamlit.config
    participant Handler as logging.StreamHandler
    participant Formatter as logging.Formatter
    
    Logger->>Logger: Remove existing streamlit_console_handler
    Logger->>Handler: Create new StreamHandler()
    Logger->>Config: Check if _config_options is initialized [lib/streamlit/logger.py:69]()
    
    alt config._config_options is present
        Config->>Logger: get_option("logger.messageFormat") [lib/streamlit/logger.py:70]()
    else config._config_options is None
        Logger->>Logger: Use DEFAULT_LOG_MESSAGE [lib/streamlit/logger.py:72]()
    end
    
    Logger->>Formatter: Create Formatter(fmt=message_format) [lib/streamlit/logger.py:75]()
    Logger->>Formatter: Set default_msec_format = "%s.%03d" [lib/streamlit/logger.py:79]()
    Logger->>Handler: setFormatter(formatter) [lib/streamlit/logger.py:80]()
    Logger->>Logger: Add handler to logger [lib/streamlit/logger.py:82]()
```

Sources: [lib/streamlit/logger.py:60-84](), [lib/streamlit/logger.py:23]()

### Default Message Format

The system defines a standard log message format that includes a high-precision timestamp, level, name, and message:

```python
DEFAULT_LOG_MESSAGE: Final = "%(asctime)s %(levelname) -7s %(name)s: %(message)s"
```

The system also enforces a specific millisecond format `"%s.%03d"` to ensure sub-second precision in logs.

Sources: [lib/streamlit/logger.py:23](), [lib/streamlit/logger.py:79]()

## External System Integration

### Tornado Web Server Logging

Streamlit overrides Tornado's default logging behavior to ensure server logs match the application's formatting and level settings. The `init_tornado_logs()` function initializes the standard Tornado loggers.

| Tornado Logger | Purpose |
|----------------|---------|
| `tornado.access` | HTTP request/response logs |
| `tornado.application` | Errors in the application code |
| `tornado.general` | General low-level server events |

This function is safe to call even when the Server is not running because it does not import Tornado directly.

Sources: [lib/streamlit/logger.py:91-101]()

## Usage Patterns

### Logger Acquisition Pattern

Standard usage within any Streamlit module involves importing the `logger` utility and passing `__name__` to ensure the logger is named after the module file path.

```python
from streamlit import logger
LOG = logger.get_logger(__name__)

LOG.info("Initializing component...")
```

Sources: [lib/streamlit/__init__.py:61](), [lib/streamlit/delta_generator.py:39](), [lib/streamlit/runtime/app_session.py:29]()

### Configuration Updates

When the configuration system reloads or updates, it can trigger `update_formatter()`, which iterates through all registered loggers in the `_loggers` dictionary and reapplies the formatting logic defined in `setup_formatter()`.

Sources: [lib/streamlit/logger.py:86-89]()

## Testing and Validation

The logging system is validated via `lib/tests/streamlit/logger_test.py`. Key test cases include:

1.  **Level Setting**: Verifying that `set_log_level` correctly updates the underlying `logging` module levels [lib/tests/streamlit/logger_test.py:35-47]().
2.  **Error Handling**: Ensuring that invalid log levels cause a `SystemExit` with code 1 [lib/tests/streamlit/logger_test.py:48-53]().
3.  **Formatter Logic**: Using `unittest.mock.patch` to simulate different configuration states and verifying that the `StreamHandler` receives the correct format string [lib/tests/streamlit/logger_test.py:63-80]().
4.  **Tornado Integration**: Confirming that `init_tornado_logs` populates the `_loggers` registry with the expected Tornado-specific keys [lib/tests/streamlit/logger_test.py:81-86]().

Sources: [lib/tests/streamlit/logger_test.py:1-86]()

---

# Page: Custom Components & Extensions

# Custom Components & Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/bidi_components/basics.py](e2e_playwright/bidi_components/basics.py)
- [e2e_playwright/bidi_components/session_state_interactions.py](e2e_playwright/bidi_components/session_state_interactions.py)
- [frontend/component-v2-lib/.gitignore](frontend/component-v2-lib/.gitignore)
- [frontend/component-v2-lib/LICENSE](frontend/component-v2-lib/LICENSE)
- [frontend/component-v2-lib/README.md](frontend/component-v2-lib/README.md)
- [frontend/component-v2-lib/src/index.test.ts](frontend/component-v2-lib/src/index.test.ts)
- [frontend/component-v2-lib/src/index.ts](frontend/component-v2-lib/src/index.ts)
- [frontend/component-v2-lib/src/types.ts](frontend/component-v2-lib/src/types.ts)
- [frontend/lib/src/components/widgets/BidiComponent/BidiComponentContext.tsx](frontend/lib/src/components/widgets/BidiComponent/BidiComponentContext.tsx)
- [lib/streamlit/components/lib/__init__.py](lib/streamlit/components/lib/__init__.py)
- [lib/streamlit/components/lib/local_component_registry.py](lib/streamlit/components/lib/local_component_registry.py)
- [lib/streamlit/components/types/__init__.py](lib/streamlit/components/types/__init__.py)
- [lib/streamlit/components/types/base_component_registry.py](lib/streamlit/components/types/base_component_registry.py)
- [lib/streamlit/components/types/base_custom_component.py](lib/streamlit/components/types/base_custom_component.py)
- [lib/streamlit/components/v1/__init__.py](lib/streamlit/components/v1/__init__.py)
- [lib/streamlit/components/v1/component_registry.py](lib/streamlit/components/v1/component_registry.py)
- [lib/streamlit/components/v1/components.py](lib/streamlit/components/v1/components.py)
- [lib/streamlit/components/v1/custom_component.py](lib/streamlit/components/v1/custom_component.py)
- [lib/streamlit/components/v2/__init__.py](lib/streamlit/components/v2/__init__.py)
- [lib/streamlit/components/v2/bidi_component/__init__.py](lib/streamlit/components/v2/bidi_component/__init__.py)
- [lib/streamlit/components/v2/bidi_component/constants.py](lib/streamlit/components/v2/bidi_component/constants.py)
- [lib/streamlit/components/v2/bidi_component/main.py](lib/streamlit/components/v2/bidi_component/main.py)
- [lib/streamlit/components/v2/bidi_component/serialization.py](lib/streamlit/components/v2/bidi_component/serialization.py)
- [lib/streamlit/components/v2/bidi_component/state.py](lib/streamlit/components/v2/bidi_component/state.py)
- [lib/streamlit/components/v2/presentation.py](lib/streamlit/components/v2/presentation.py)
- [lib/streamlit/components/v2/types.py](lib/streamlit/components/v2/types.py)
- [lib/streamlit/runtime/state/presentation.py](lib/streamlit/runtime/state/presentation.py)
- [lib/tests/streamlit/components/v2/bidi_component/__init__.py](lib/tests/streamlit/components/v2/bidi_component/__init__.py)
- [lib/tests/streamlit/components/v2/bidi_component/test_serialization.py](lib/tests/streamlit/components/v2/bidi_component/test_serialization.py)
- [lib/tests/streamlit/components/v2/bidi_component/test_state.py](lib/tests/streamlit/components/v2/bidi_component/test_state.py)
- [lib/tests/streamlit/components/v2/test_bidi_component.py](lib/tests/streamlit/components/v2/test_bidi_component.py)
- [lib/tests/streamlit/components_test.py](lib/tests/streamlit/components_test.py)
- [lib/tests/streamlit/runtime/state/test_presentation.py](lib/tests/streamlit/runtime/state/test_presentation.py)

</details>



Custom Components allow developers to extend Streamlit's capabilities by integrating third-party JavaScript libraries and custom HTML/CSS into the Streamlit runtime. The system supports two primary paradigms: the original iframe-based **v1 API** and the next-generation bidirectional **v2 API**.

## Overview of Component Architecture

The component system bridges the Python backend and the React-based frontend. Components are registered via a registry and rendered within the frontend as isolated units.

*   **Registry**: Manages the mapping between component names and their physical locations (local paths or remote URLs) [lib/streamlit/components/v1/component_registry.py:36-37]().
*   **Communication**: v1 components communicate via `window.postMessage` across an iframe boundary [frontend/lib/src/components/widgets/CustomComponent/componentUtils.tsx:60-61](), while v2 components utilize a more integrated bidirectional state synchronization [lib/streamlit/components/v2/bidi_component/main.py:28-29]().
*   **Static Serving**: Streamlit includes specialized Tornado and Starlette handlers to serve component assets securely, ensuring they cannot access files outside their designated root [lib/streamlit/web/server/component_request_handler.py:34-53]().

### Component System Entities

The following diagram illustrates the relationship between the Python API calls and the internal registry/serving mechanisms.

**Component Registration and Discovery**
```mermaid
graph TD
    UserScript["User Script"] -- "declare_component()" --> v1_API["streamlit.components.v1"]
    v1_API -- "registers" --> ComponentRegistry["ComponentRegistry (Singleton)"]
    
    ComponentRegistry -- "get_component_path()" --> ComponentRequestHandler["ComponentRequestHandler (Tornado/Starlette)"]
    
    subgraph "Frontend Rendering"
        ComponentInstance["ComponentInstance.tsx"] -- "getComponentURL()" --> FrontendRegistry["ComponentRegistry.ts"]
        FrontendRegistry -- "HTTP GET /component/name/index.html" --> ComponentRequestHandler
    end

    ComponentRequestHandler -- "build_safe_abspath()" --> FileSystem["Local File System"]
```
Sources: [lib/streamlit/components/v1/component_registry.py:36-37](), [lib/streamlit/web/server/component_request_handler.py:34-53](), [frontend/lib/src/components/widgets/CustomComponent/ComponentInstance.tsx:92-98](), [lib/streamlit/web/server/component_file_utils.py:23-26]()

---

## Components v1 API

The v1 API is the standard way to create custom widgets. It uses `declare_component` to create a bridge to a frontend application (typically React, Vue, or plain HTML) hosted either on a dev server or as a static directory.

*   **Iframe Isolation**: Every v1 component is wrapped in a sandboxed `<iframe>` to prevent CSS/JS collisions with the main Streamlit app [frontend/lib/src/components/widgets/CustomComponent/ComponentInstance.tsx:47-49]().
*   **Serialization**: Arguments passed in Python are serialized to JSON. Large data structures like DataFrames are converted to Apache Arrow format for efficient transfer [lib/streamlit/components/v1/custom_component.py:148-152]().
*   **Widget Integration**: Components act as widgets, meaning they can return values to the Python script and trigger reruns via `register_widget` [lib/streamlit/components/v1/components.py:31-31]().

For details, see [Components v1 API](#15.1).

**Sources:** [lib/streamlit/components/v1/components.py:24-38](), [lib/streamlit/components/v1/custom_component.py:44-106](), [frontend/lib/src/components/widgets/CustomComponent/ComponentInstance.tsx:72-113]()

---

## Components v2 & BidiComponent

Components v2 introduces the `BidiComponent` (Bidirectional Component), designed for tighter integration and more complex state interactions.

*   **Bidirectional State**: Unlike v1, which primarily pushes data down and receives values back, v2 supports more granular event triggers and shared state synchronization [lib/streamlit/components/v2/bidi_component/state.py:32-33](). The `ComponentResult` object [lib/streamlit/components/v2/bidi_component/state.py:34-52]() encapsulates both state and trigger values.
*   **Trigger System**: Uses internal keys (prefixed with `$$STREAMLIT_INTERNAL_KEY_`) to handle events like clicks or changes without cluttering the user's `st.session_state` [lib/streamlit/components/v2/bidi_component/main.py:109-116](). The `_make_trigger_id` function [lib/streamlit/components/v2/bidi_component/main.py:78-116]() generates these internal IDs.
*   **Content Handling**: The `_register_component` function [lib/streamlit/components/v2/__init__.py:40-105]() allows for inline HTML, CSS, and JS content, or paths to asset files. The `BidiComponentManager` [lib/streamlit/components/v2/component_manager.py:33-34]() handles registration and re-resolution of these assets.

For details, see [Components v2 & BidiComponent](#15.2).

**Sources:** [lib/streamlit/components/v2/bidi_component/main.py:28-31](), [lib/tests/streamlit/components/v2/test_bidi_component.py:51-69](), [lib/streamlit/components/v2/component_manager.py:33-34]()

---

## Component Serving & Security

Custom components pose a security risk if they can access the host's filesystem. Streamlit employs several layers of protection:

| Feature | Implementation | Description |
| :--- | :--- | :--- |
| **Path Validation** | `build_safe_abspath` | Ensures requested files are strictly within the component's registered directory [lib/streamlit/web/server/component_file_utils.py:23-26](). |
| **CORS** | `set_default_headers` | Dynamically allows origins based on configuration or allow-lists [lib/streamlit/web/server/component_request_handler.py:84-91](). |
| **Iframe Sandbox** | `DEFAULT_IFRAME_SANDBOX_POLICY` | Restricts component capabilities (e.g., no top-level navigation) [frontend/lib/src/components/widgets/CustomComponent/ComponentInstance.tsx:48-48](). |
| **MIME Guessing** | `guess_content_type` | Ensures correct `Content-Type` headers for served assets [lib/streamlit/web/server/app_static_file_handler.py:24-24](). |

**Component Request Flow**
```mermaid
sequenceDiagram
    participant Browser
    participant AppStaticFileHandler
    participant ComponentRequestHandler
    participant Registry as ComponentRegistry

    Browser->>ComponentRequestHandler: GET /component/my_comp/index.html
    ComponentRequestHandler->>Registry: get_component_path("my_comp")
    Registry-->>ComponentRequestHandler: /path/to/my_comp
    ComponentRequestHandler->>ComponentRequestHandler: build_safe_abspath("/path/to/my_comp", "index.html")
    Note over ComponentRequestHandler: Check for directory traversal (..)
    ComponentRequestHandler->>Browser: 200 OK (File Contents)
```
Sources: [lib/streamlit/web/server/component_request_handler.py:38-67](), [lib/streamlit/web/server/app_static_file_handler.py:32-42](), [lib/streamlit/web/server/component_file_utils.py:23-26]()

**Sources:** [lib/streamlit/web/server/component_request_handler.py:34-102](), [lib/streamlit/web/server/app_static_file_handler.py:32-71](), [frontend/lib/src/components/widgets/CustomComponent/ComponentInstance.tsx:46-51]()

---

# Page: Components v1 API

# Components v1 API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/custom_components/component_errors_test.py](e2e_playwright/custom_components/component_errors_test.py)
- [e2e_playwright/st_components_v1.py](e2e_playwright/st_components_v1.py)
- [e2e_playwright/st_components_v1_test.py](e2e_playwright/st_components_v1_test.py)
- [e2e_playwright/st_iframe.py](e2e_playwright/st_iframe.py)
- [e2e_playwright/st_iframe_test.py](e2e_playwright/st_iframe_test.py)
- [frontend/lib/src/FileUploadClient.test.ts](frontend/lib/src/FileUploadClient.test.ts)
- [frontend/lib/src/components/elements/IFrame/IFrame.test.tsx](frontend/lib/src/components/elements/IFrame/IFrame.test.tsx)
- [frontend/lib/src/components/elements/IFrame/IFrame.tsx](frontend/lib/src/components/elements/IFrame/IFrame.tsx)
- [frontend/lib/src/components/widgets/CustomComponent/ComponentInstance.test.tsx](frontend/lib/src/components/widgets/CustomComponent/ComponentInstance.test.tsx)
- [frontend/lib/src/components/widgets/CustomComponent/ComponentInstance.tsx](frontend/lib/src/components/widgets/CustomComponent/ComponentInstance.tsx)
- [frontend/lib/src/components/widgets/CustomComponent/ComponentRegistry.ts](frontend/lib/src/components/widgets/CustomComponent/ComponentRegistry.ts)
- [frontend/lib/src/components/widgets/CustomComponent/componentUtils.test.ts](frontend/lib/src/components/widgets/CustomComponent/componentUtils.test.ts)
- [frontend/lib/src/components/widgets/CustomComponent/componentUtils.tsx](frontend/lib/src/components/widgets/CustomComponent/componentUtils.tsx)
- [lib/streamlit/components/lib/__init__.py](lib/streamlit/components/lib/__init__.py)
- [lib/streamlit/components/lib/local_component_registry.py](lib/streamlit/components/lib/local_component_registry.py)
- [lib/streamlit/components/types/__init__.py](lib/streamlit/components/types/__init__.py)
- [lib/streamlit/components/types/base_component_registry.py](lib/streamlit/components/types/base_component_registry.py)
- [lib/streamlit/components/types/base_custom_component.py](lib/streamlit/components/types/base_custom_component.py)
- [lib/streamlit/components/v1/__init__.py](lib/streamlit/components/v1/__init__.py)
- [lib/streamlit/components/v1/component_registry.py](lib/streamlit/components/v1/component_registry.py)
- [lib/streamlit/components/v1/components.py](lib/streamlit/components/v1/components.py)
- [lib/streamlit/components/v1/custom_component.py](lib/streamlit/components/v1/custom_component.py)
- [lib/streamlit/elements/iframe.py](lib/streamlit/elements/iframe.py)
- [lib/tests/streamlit/components_test.py](lib/tests/streamlit/components_test.py)
- [lib/tests/streamlit/elements/iframe_test.py](lib/tests/streamlit/elements/iframe_test.py)
- [lib/tests/streamlit/typing/iframe_types.py](lib/tests/streamlit/typing/iframe_types.py)
- [proto/streamlit/proto/Components.proto](proto/streamlit/proto/Components.proto)
- [proto/streamlit/proto/IFrame.proto](proto/streamlit/proto/IFrame.proto)

</details>



The Components v1 API is the original framework for extending Streamlit with custom frontend functionality. It allows developers to build bi-directional components using HTML, JavaScript, and CSS, which are rendered within an `iframe` and communicate with the Streamlit Python backend via a postMessage-based protocol.

## Component Declaration

Custom components are initialized using `declare_component`, which registers the component with the Streamlit runtime and defines how the frontend assets are served.

### `declare_component`
This function is the entry point for creating a component. It takes a name and either a `path` (for local development/distributed packages) or a `url` (for development with a hot-reloading server) [lib/streamlit/components/v1/component_registry.py:53-125]().

- **Name Generation**: The component name is automatically prefixed with the Python module name to ensure uniqueness across different packages [lib/streamlit/components/v1/component_registry.py:33-50]().
- **Registry Registration**: When called, it registers the component's absolute path in the `ComponentRegistry` [lib/streamlit/components/v1/component_registry.py:132-133]().

### Data Flow: Declaration to Frontend
The following diagram illustrates how a component declared in Python is registered and eventually identified by the frontend.

**Component Registration Flow**
```mermaid
graph TD
    subgraph "Python Space"
        A["st.components.v1.declare_component('my_comp', path='...')"] -- calls --> B["ComponentRegistry.register_component"]
        B -- creates --> C["CustomComponent Instance"]
    end

    subgraph "Registry Management"
        C -- stored in --> D["ComponentRegistry._components (Dict)"]
    end

    subgraph "Frontend Space"
        E["ComponentInstance.tsx"] -- requests URL via --> F["ComponentRegistry.ts"]
        F -- fetches from --> G["/component/{name}/{path}"]
    end

    D -. "Serves metadata to" .-> G
```
Sources: [lib/streamlit/components/v1/component_registry.py:25-133](), [frontend/lib/src/components/widgets/CustomComponent/ComponentInstance.tsx:88-113](), [frontend/lib/src/components/widgets/CustomComponent/ComponentRegistry.ts](), [lib/streamlit/components/v1/custom_component.py:48-51]()

## Communication Model

The v1 API uses an asynchronous, iframe-based communication model. The backend sends data to the component via "render" messages, and the component sends data back to Streamlit via "widget state" updates.

### Backend to Frontend (Marshalling)
When a component instance is created in a script (`my_component(arg1=val)`), the `CustomComponent.create_instance` method is called [lib/streamlit/components/v1/custom_component.py:70-79]().

1.  **Argument Serialization**: Arguments are split into JSON-serializable values and "special" arguments (Bytes or DataFrames) [lib/streamlit/components/v1/custom_component.py:153-166]().
2.  **Protobuf Generation**: The data is packed into a `ComponentInstance` protobuf message [proto/streamlit/proto/Components.proto]().
3.  **Delta Enqueuing**: The message is enqueued via the `DeltaGenerator` to be sent over the WebSocket [lib/streamlit/components/v1/custom_component.py:176-177]().

### Frontend to Backend (Widget State)
The frontend component uses the `Streamlit.setComponentValue` JS API.
1.  **postMessage**: The iframe sends a `COMPONENT_SET_VALUE` message to the parent Streamlit window [frontend/lib/src/components/widgets/CustomComponent/componentUtils.tsx:110-130]().
2.  **Widget Update**: Streamlit's `WidgetStateManager` receives this, updates the internal widget state, and triggers a script rerun [frontend/lib/src/components/widgets/CustomComponent/ComponentInstance.tsx:285-300]().

**Bi-directional Communication Detail**
```mermaid
sequenceDiagram
    participant P as "Python Script"
    participant B as "Streamlit Backend"
    participant F as "Streamlit Frontend (React)"
    participant I as "Component Iframe"

    P->>B: "my_component(name='Streamlit')"
    B->>F: "ForwardMsg (ComponentInstance Proto)"
    F->>I: "postMessage (type: RENDER, args: {name: 'Streamlit'})"
    Note over I: "User interacts with UI"
    I->>F: "postMessage (type: SET_VALUE, value: 42)"
    F->>B: "BackMsg (WidgetState Update)"
    B->>P: "Rerun script with value=42"
```
Sources: [lib/streamlit/components/v1/custom_component.py:176-177](), [frontend/lib/src/components/widgets/CustomComponent/ComponentInstance.tsx:285-300](), [frontend/lib/src/components/widgets/CustomComponent/componentUtils.tsx:110-130]()

## Static File Serving

Streamlit provides dedicated HTTP handlers to serve the frontend assets (HTML, JS, CSS) of custom components.

### `ComponentRegistry`
The `ComponentRegistry` class (Python) manages the registration and retrieval of `CustomComponent` objects. It acts as a singleton, accessible via `ComponentRegistry.instance()` [lib/streamlit/components/v1/component_registry.py:142-147]().
- **`register_component`**: Stores a `CustomComponent` instance, mapping its name to its definition [lib/streamlit/components/v1/component_registry.py:132-133]().
- **`get_component_path`**: Returns the absolute path of a registered component, used for serving static files [lib/tests/streamlit/components_test.py:171-173]().

### `IframeMixin`
The `IframeMixin` provides the `_iframe` and `_html` methods, which are used by `st.iframe` and `st.html` respectively. These methods generate `IFrameProto` messages that instruct the frontend to render an iframe [lib/streamlit/elements/iframe.py:83-177]().
- **`_iframe`**: Embeds a remote URL in an iframe [lib/streamlit/elements/iframe.py:84-167]().
- **`_html`**: Displays an HTML string in an iframe using `srcdoc` [lib/streamlit/elements/iframe.py:169-187]().
- **`tab_index`**: Both methods support a `tab_index` parameter to control keyboard navigation focus [lib/streamlit/elements/iframe.py:127-147]().

### `IFrame.tsx`
This React component renders the `iframe` element in the frontend.
- **`src` vs `srcdoc`**: It prioritizes `src` for external URLs and falls back to `srcdoc` for embedding HTML content directly [frontend/lib/src/components/elements/IFrame/IFrame.tsx:127-130]().
- **Auto-sizing**: For `srcdoc` content, it injects `AUTO_SIZE_SCRIPT` to measure content dimensions and communicate them back to the parent window via `postMessage` [frontend/lib/src/components/elements/IFrame/IFrame.tsx:44-92](). This allows the iframe to dynamically adjust its height to fit its content [frontend/lib/src/components/elements/IFrame/IFrame.tsx:150-178]().
- **Security Policies**: It applies `DEFAULT_IFRAME_FEATURE_POLICY` and `DEFAULT_IFRAME_SANDBOX_POLICY` to enhance security [frontend/lib/src/components/elements/IFrame/IFrame.tsx:21-22]().

## Implementation Details

### `CustomComponent`
The `CustomComponent` class (Python) represents a declared component. It inherits from `BaseCustomComponent` and provides the `__call__` and `create_instance` methods for rendering the component in a Streamlit app [lib/streamlit/components/v1/custom_component.py:48-79]().
- **`MarshallComponentException`**: Raised for errors during argument marshalling [lib/streamlit/components/v1/custom_component.py:44-45]().
- **Argument Handling**: It processes `default`, `key`, `on_change`, and `tab_index` parameters, along with arbitrary `kwargs` passed to the component [lib/streamlit/components/v1/custom_component.py:87-104]().
- **Data Serialization**: It distinguishes between JSON-serializable arguments, bytes-like objects, and DataFrame-like objects, serializing them appropriately for transmission to the frontend [lib/streamlit/components/v1/custom_component.py:153-166]().

### `ComponentInstance.tsx`
The primary React component responsible for rendering the v1 iframe.
- **Ready Timeout**: If the component does not send a `COMPONENT_READY` message within 60 seconds, a warning is displayed to the user [frontend/lib/src/components/widgets/CustomComponent/ComponentInstance.tsx:69-70]().
- **Theme Injection**: It automatically exports the current Streamlit theme and sends it to the component during the `RENDER` message so the component can match the app's look and feel [frontend/lib/src/components/widgets/CustomComponent/ComponentInstance.tsx:245-260]().
- **Sandbox Policy**: Iframes are restricted with a default sandbox policy (`allow-scripts`, `allow-same-origin`, etc.) to provide a security layer [frontend/lib/src/components/widgets/CustomComponent/ComponentInstance.tsx:46-47]().

### `component_arrow.py`
A utility for marshalling complex data types like DataFrames into the Arrow format for efficient transfer to the component.

| Function | Role |
| :--- | :--- |
| `marshall` | Converts a DataFrame-like object into an `ArrowTable` proto [lib/streamlit/components/v1/custom_component.py:164](). |
| `_maybe_tuple_to_list` | Normalizes data structures before serialization [lib/tests/streamlit/components_test.py:35](). |

Sources: [lib/streamlit/components/v1/custom_component.py:44-177](), [frontend/lib/src/components/widgets/CustomComponent/ComponentInstance.tsx:69-70](), [frontend/lib/src/components/widgets/CustomComponent/ComponentInstance.tsx:245-260](), [frontend/lib/src/components/widgets/CustomComponent/ComponentInstance.tsx:46-47](), [lib/streamlit/components/v1/component_arrow.py](), [lib/tests/streamlit/components_test.py:35]()

---

# Page: Components v2 & BidiComponent

# Components v2 & BidiComponent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/bidi_components/basics.py](e2e_playwright/bidi_components/basics.py)
- [e2e_playwright/bidi_components/session_state_interactions.py](e2e_playwright/bidi_components/session_state_interactions.py)
- [frontend/app/src/components/GlobalHotkeys/GlobalHotkeys.test.tsx](frontend/app/src/components/GlobalHotkeys/GlobalHotkeys.test.tsx)
- [frontend/app/src/components/GlobalHotkeys/GlobalHotkeys.tsx](frontend/app/src/components/GlobalHotkeys/GlobalHotkeys.tsx)
- [frontend/app/src/util/ScreenCastRecorder.test.ts](frontend/app/src/util/ScreenCastRecorder.test.ts)
- [frontend/component-v2-lib/.gitignore](frontend/component-v2-lib/.gitignore)
- [frontend/component-v2-lib/LICENSE](frontend/component-v2-lib/LICENSE)
- [frontend/component-v2-lib/README.md](frontend/component-v2-lib/README.md)
- [frontend/component-v2-lib/src/index.test.ts](frontend/component-v2-lib/src/index.test.ts)
- [frontend/component-v2-lib/src/index.ts](frontend/component-v2-lib/src/index.ts)
- [frontend/component-v2-lib/src/types.ts](frontend/component-v2-lib/src/types.ts)
- [frontend/lib/src/components/elements/ChatMessage/ChatMessage.test.tsx](frontend/lib/src/components/elements/ChatMessage/ChatMessage.test.tsx)
- [frontend/lib/src/components/elements/DeckGlJsonChart/patchLumaCanvasContext.test.ts](frontend/lib/src/components/elements/DeckGlJsonChart/patchLumaCanvasContext.test.ts)
- [frontend/lib/src/components/elements/DeckGlJsonChart/utils/mapShell.test.ts](frontend/lib/src/components/elements/DeckGlJsonChart/utils/mapShell.test.ts)
- [frontend/lib/src/components/widgets/BidiComponent/BidiComponent.test.tsx](frontend/lib/src/components/widgets/BidiComponent/BidiComponent.test.tsx)
- [frontend/lib/src/components/widgets/BidiComponent/BidiComponentContext.tsx](frontend/lib/src/components/widgets/BidiComponent/BidiComponentContext.tsx)
- [frontend/lib/src/components/widgets/BidiComponent/hooks/useHandleHtmlAndCssContent.ts](frontend/lib/src/components/widgets/BidiComponent/hooks/useHandleHtmlAndCssContent.ts)
- [frontend/lib/src/components/widgets/BidiComponent/hooks/useHandleJsContent.ts](frontend/lib/src/components/widgets/BidiComponent/hooks/useHandleJsContent.ts)
- [frontend/lib/src/components/widgets/BidiComponent/utils/blobUrl.test.ts](frontend/lib/src/components/widgets/BidiComponent/utils/blobUrl.test.ts)
- [frontend/lib/src/components/widgets/BidiComponent/utils/blobUrl.ts](frontend/lib/src/components/widgets/BidiComponent/utils/blobUrl.ts)
- [frontend/lib/src/components/widgets/ChatInput/fileUpload/createFileUploadHandler.test.ts](frontend/lib/src/components/widgets/ChatInput/fileUpload/createFileUploadHandler.test.ts)
- [frontend/lib/src/components/widgets/Pagination/Pagination.test.tsx](frontend/lib/src/components/widgets/Pagination/Pagination.test.tsx)
- [lib/streamlit/components/v2/__init__.py](lib/streamlit/components/v2/__init__.py)
- [lib/streamlit/components/v2/bidi_component/__init__.py](lib/streamlit/components/v2/bidi_component/__init__.py)
- [lib/streamlit/components/v2/bidi_component/constants.py](lib/streamlit/components/v2/bidi_component/constants.py)
- [lib/streamlit/components/v2/bidi_component/main.py](lib/streamlit/components/v2/bidi_component/main.py)
- [lib/streamlit/components/v2/bidi_component/serialization.py](lib/streamlit/components/v2/bidi_component/serialization.py)
- [lib/streamlit/components/v2/bidi_component/state.py](lib/streamlit/components/v2/bidi_component/state.py)
- [lib/streamlit/components/v2/component_file_watcher.py](lib/streamlit/components/v2/component_file_watcher.py)
- [lib/streamlit/components/v2/component_path_utils.py](lib/streamlit/components/v2/component_path_utils.py)
- [lib/streamlit/components/v2/component_registry.py](lib/streamlit/components/v2/component_registry.py)
- [lib/streamlit/components/v2/presentation.py](lib/streamlit/components/v2/presentation.py)
- [lib/streamlit/components/v2/types.py](lib/streamlit/components/v2/types.py)
- [lib/streamlit/path_security.py](lib/streamlit/path_security.py)
- [lib/streamlit/runtime/state/presentation.py](lib/streamlit/runtime/state/presentation.py)
- [lib/streamlit/url_util.py](lib/streamlit/url_util.py)
- [lib/streamlit/web/server/starlette/starlette_path_security_middleware.py](lib/streamlit/web/server/starlette/starlette_path_security_middleware.py)
- [lib/tests/streamlit/components/v2/bidi_component/__init__.py](lib/tests/streamlit/components/v2/bidi_component/__init__.py)
- [lib/tests/streamlit/components/v2/bidi_component/test_serialization.py](lib/tests/streamlit/components/v2/bidi_component/test_serialization.py)
- [lib/tests/streamlit/components/v2/bidi_component/test_state.py](lib/tests/streamlit/components/v2/bidi_component/test_state.py)
- [lib/tests/streamlit/components/v2/test_bidi_component.py](lib/tests/streamlit/components/v2/test_bidi_component.py)
- [lib/tests/streamlit/components/v2/test_component_file_watcher.py](lib/tests/streamlit/components/v2/test_component_file_watcher.py)
- [lib/tests/streamlit/components/v2/test_component_path_utils.py](lib/tests/streamlit/components/v2/test_component_path_utils.py)
- [lib/tests/streamlit/components/v2/test_component_registry.py](lib/tests/streamlit/components/v2/test_component_registry.py)
- [lib/tests/streamlit/path_security_test.py](lib/tests/streamlit/path_security_test.py)
- [lib/tests/streamlit/runtime/state/test_presentation.py](lib/tests/streamlit/runtime/state/test_presentation.py)
- [lib/tests/streamlit/url_util_test.py](lib/tests/streamlit/url_util_test.py)
- [lib/tests/streamlit/web/server/starlette/starlette_path_security_middleware_test.py](lib/tests/streamlit/web/server/starlette/starlette_path_security_middleware_test.py)

</details>



Components v2 (CCv2) is the next-generation architecture for Streamlit custom components. Unlike the iframe-based Components v1, CCv2 focuses on **bidirectional synchronization** (BidiComponent) between the Python backend and the frontend DOM. It allows developers to define components using raw HTML, CSS, and JavaScript while maintaining tight integration with Streamlit's widget state and callback systems.

## Overview and Data Flow

The `BidiComponent` system allows a component to exist as a first-class widget. It synchronizes state properties and triggers events that can execute Python callbacks. The data flow follows a specific path from Python registration to frontend execution and back to Python state updates.

### High-Level Component Lifecycle

1.  **Registration**: A component is defined via `st.components.v2.component`, specifying its assets (HTML, JS, CSS) [lib/streamlit/components/v2/__init__.py:104-111]().
2.  **Mounting**: The returned callable is invoked in the script, sending a `BidiComponent` protobuf to the frontend [lib/streamlit/components/v2/__init__.py:144-152]().
3.  **Rendering**: The frontend `BidiComponent.tsx` receives the message and injects the HTML/CSS into the DOM (optionally sandboxed in a Shadow Root) [frontend/lib/src/components/widgets/BidiComponent/BidiComponent.test.tsx:115-154]().
4.  **Execution**: The component's JavaScript is executed, receiving a `component` object with methods to update state [frontend/lib/src/components/widgets/BidiComponent/hooks/useHandleJsContent.ts:131-139]().
5.  **Synchronization**: Frontend calls to `setStateValue` or `setTriggerValue` update the `WidgetStateManager`, which sends a `BackMsg` to the Python runtime [frontend/lib/src/components/widgets/BidiComponent/hooks/useHandleJsContent.ts:83-129]().

### Code Entity Bridge: Python to Protobuf

The following diagram illustrates how Python entities map to the `BidiComponent` protocol buffer fields.

**Title: Python to Protobuf Mapping**
```mermaid
graph TD
    subgraph "Python Space"
        A["st.components.v2.component()"] --> B["BidiComponentMixin._bidi_component"]
        B --> C["compute_and_register_element_id"]
    end

    subgraph "Protobuf Entity (BidiComponent_pb2)"
        C --> D["id"]
        B --> E["component_name"]
        B --> F["html_content"]
        B --> G["js_content / js_source_path"]
        B --> H["css_content / css_source_path"]
        B --> I["oneof data (json/arrow/bytes/mixed)"]
    end

    style D stroke-width:2px
    style I stroke-width:2px
```
Sources: [lib/streamlit/components/v2/bidi_component/main.py:228-260](), [lib/streamlit/proto/BidiComponent_pb2.py:1-50]()

## The BidiComponent API

### Python Registration and Mounting
The `st.components.v2.component` function acts as a factory. It registers the component with the `BidiComponentManager` and returns a `ComponentRenderer` callable [lib/streamlit/components/v2/__init__.py:104-141]().

When the component is mounted, it supports:
- **`data`**: Mixed payloads including JSON, Arrow (DataFrames), and raw bytes [lib/streamlit/components/v2/types.py:80-95]().
- **`on_<key>_change`**: Callbacks that trigger when the frontend updates a specific state or trigger key [lib/streamlit/components/v2/types.py:144-157]().
- **`default`**: Initial values for state properties [lib/streamlit/components/v2/types.py:96-101]().

### Frontend Library: `component-v2-lib`
The `@streamlit/component-v2-lib` package provides the TypeScript interfaces for component authors. The primary interface is `FrontendRendererArgs` [frontend/component-v2-lib/src/types.ts:114-117]().

| Property | Type | Description |
| :--- | :--- | :--- |
| `data` | `TData` | The serialized data payload from Python. |
| `parentElement` | `HTMLElement \| ShadowRoot` | The container where the component is mounted. |
| `setStateValue` | `Function` | Updates persistent state (survives reruns). |
| `setTriggerValue` | `Function` | Fires a transient event (resets to null after rerun). |

Sources: [frontend/component-v2-lib/src/types.ts:118-185]()

## Bidirectional State Synchronization

State in CCv2 is split into two categories: persistent **State** and transient **Triggers**.

### State vs. Triggers
- **State**: Set via `setStateValue(name, value)`. These values are stored in the `WidgetStateManager` and persist across script runs until the user or the frontend changes them [frontend/lib/src/components/widgets/BidiComponent/hooks/useHandleJsContent.ts:83-104]().
- **Triggers**: Set via `setTriggerValue(name, value)`. These are intended for events like clicks. In Python, they are reset to `None` after the script run that processed the event [lib/streamlit/components/v2/bidi_component/state.py:47-50]().

### Trigger ID Generation
Triggers are implemented as "internal" widgets. Their IDs are derived from the base component ID and the event name, separated by `__` [lib/streamlit/components/v2/bidi_component/main.py:77-115](). These IDs are prefixed with `$$STREAMLIT_INTERNAL_KEY` so they do not appear in the user-facing `st.session_state` [lib/tests/streamlit/components/v2/test_bidi_component.py:83-96]().

**Title: State Synchronization Flow**
```mermaid
sequenceDiagram
    participant JS as "Frontend JS (Component)"
    participant WSM as "WidgetStateManager"
    participant SR as "ScriptRunner (Python)"
    participant SS as "SessionState"

    JS->>WSM: setStateValue('my_val', 10)
    WSM->>SR: BackMsg (Update Widget)
    SR->>SS: Update value for component_id
    SR->>SR: Rerun Script
    SR->>JS: ForwardMsg (New Data)

    JS->>WSM: setTriggerValue('click', true)
    WSM->>WSM: makeTriggerAggregatorId()
    WSM->>SR: BackMsg (Trigger Event)
    SR->>SS: Set trigger_id = true
    SR->>SR: Execute on_click_change()
    SR->>SS: Reset trigger_id = None (after run)
```
Sources: [frontend/lib/src/components/widgets/BidiComponent/hooks/useHandleJsContent.ts:83-129](), [lib/streamlit/components/v2/bidi_component/main.py:77-115](), [lib/streamlit/components/v2/presentation.py:22-40]()

## Implementation Details

### Content Handling
The frontend uses specialized hooks to manage the lifecycle of injected content:
- **`useHandleHtmlAndCssContent`**: Injects HTML using `createContextualFragment` and appends `<style>` or `<link>` tags for CSS [frontend/lib/src/components/widgets/BidiComponent/hooks/useHandleHtmlAndCssContent.ts:86-94]().
- **`useHandleJsContent`**: Loads JavaScript via a Blob URL (for inline JS) or dynamic `import()` (for files). It executes the default export function and manages the `CleanupFunction` returned by the component [frontend/lib/src/components/widgets/BidiComponent/hooks/useHandleJsContent.ts:175-183]().

### Component File Watcher
The `ComponentFileWatcher` [lib/streamlit/components/v2/component_file_watcher.py]() is responsible for monitoring changes in component asset files (HTML, CSS, JS). When a change is detected, it triggers a re-registration of the component, ensuring that the latest version is served to the frontend. This is crucial for a smooth development experience.

Sources: [lib/streamlit/components/v2/component_file_watcher.py]()

### Path Security
Streamlit employs path security mechanisms to prevent components from accessing arbitrary files on the server's filesystem.
- `ComponentPathUtils` [lib/streamlit/components/v2/component_path_utils.py]() provides utilities for validating and resolving component paths, ensuring they are within the allowed asset directory.
- `starlette_path_security_middleware` [lib/streamlit/web/server/starlette/starlette_path_security_middleware.py]() intercepts requests to static files and verifies that the requested paths are safe and authorized. This prevents directory traversal attacks and unauthorized file access.

Sources: [lib/streamlit/components/v2/component_path_utils.py](), [lib/streamlit/web/server/starlette/starlette_path_security_middleware.py](), [lib/tests/streamlit/path_security_test.py]()

### Presentation Layer
The `ComponentResult` returned in Python is an `AttributeDictionary` that merges state and trigger values [lib/streamlit/components/v2/bidi_component/state.py:34-52]().

The `make_bidi_component_presenter` ensures that when a user accesses `st.session_state[key]`, they receive this merged object. It also handles the logic of returning `None` for triggers that have not fired [lib/streamlit/components/v2/presentation.py:22-40]().

### Shadow DOM Isolation
If `isolate_styles=True` is passed during component creation, the frontend renders the component inside a `ShadowRoot` [frontend/lib/src/components/widgets/BidiComponent/BidiComponent.test.tsx:115-123](). This prevents the component's CSS from leaking into the main Streamlit app and vice versa.

Sources: [lib/streamlit/components/v2/bidi_component/main.py:236](), [frontend/lib/src/components/widgets/BidiComponent/BidiComponent.test.tsx:115-123]()

---

# Page: Multi-Page Apps & Navigation

# Multi-Page Apps & Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav[dark_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav[dark_theme-firefox].png](e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav[dark_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav[dark_theme-webkit].png](e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav[dark_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav[light_theme-chromium].png](e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav[light_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav[light_theme-firefox].png](e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav[light_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav[light_theme-webkit].png](e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav[light_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav_expanded[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav_expanded[dark_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav_expanded[dark_theme-firefox].png](e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav_expanded[dark_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav_expanded[dark_theme-webkit].png](e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav_expanded[dark_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav_expanded[light_theme-chromium].png](e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav_expanded[light_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav_expanded[light_theme-firefox].png](e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav_expanded[light_theme-firefox].png)
- [e2e_playwright/multipage_apps/mpa_basics.py](e2e_playwright/multipage_apps/mpa_basics.py)
- [e2e_playwright/multipage_apps/mpa_basics_test.py](e2e_playwright/multipage_apps/mpa_basics_test.py)
- [e2e_playwright/multipage_apps/pages/02_page2.py](e2e_playwright/multipage_apps/pages/02_page2.py)
- [e2e_playwright/multipage_apps/pages/06_page_6.py](e2e_playwright/multipage_apps/pages/06_page_6.py)
- [e2e_playwright/multipage_apps_v2/mpa_v2_basics.py](e2e_playwright/multipage_apps_v2/mpa_v2_basics.py)
- [e2e_playwright/multipage_apps_v2/mpa_v2_basics_test.py](e2e_playwright/multipage_apps_v2/mpa_v2_basics_test.py)
- [e2e_playwright/multipage_apps_v2/mpa_v2_page_visibility.py](e2e_playwright/multipage_apps_v2/mpa_v2_page_visibility.py)
- [frontend/app/src/util/AppNavigation.test.ts](frontend/app/src/util/AppNavigation.test.ts)
- [frontend/app/src/util/AppNavigation.ts](frontend/app/src/util/AppNavigation.ts)
- [lib/streamlit/commands/navigation.py](lib/streamlit/commands/navigation.py)
- [lib/streamlit/navigation/page.py](lib/streamlit/navigation/page.py)
- [lib/tests/streamlit/commands/navigation_test.py](lib/tests/streamlit/commands/navigation_test.py)
- [lib/tests/streamlit/elements/link_button_test.py](lib/tests/streamlit/elements/link_button_test.py)
- [lib/tests/streamlit/elements/page_link_test.py](lib/tests/streamlit/elements/page_link_test.py)
- [lib/tests/streamlit/navigation/page_test.py](lib/tests/streamlit/navigation/page_test.py)
- [lib/tests/streamlit/toast_test.py](lib/tests/streamlit/toast_test.py)
- [lib/tests/streamlit/typing/navigation_types.py](lib/tests/streamlit/typing/navigation_types.py)

</details>



Multi-page application (MPA) support in Streamlit allows developers to structure complex applications into multiple functional areas. The system has evolved from a file-system-based convention (the `pages/` directory) to a programmatic API centered around `st.navigation` and `st.Page`. This architecture enables dynamic routing, custom navigation menus, and programmatic page switching while maintaining a unified session state.

## System Overview

The navigation system bridges the Python backend script execution with the React frontend's routing and sidebar components. When an app uses `st.navigation`, the entrypoint script acts as a persistent router that executes on every rerun, determining which sub-page to render based on the current URL or internal state.

### High-Level Navigation Architecture

The following diagram illustrates the flow from a Python `st.navigation` call to the frontend rendering of the navigation UI.

**Navigation Data Flow**
```mermaid
graph TD
    subgraph "Backend (Python)"
        A["st.navigation([Page1, Page2])"] -- "returns" --> B["StreamlitPage Object"]
        B -- ".run()" --> C["Execute Page Script/Callable"]
        A -- "sends" --> D["NavigationProto"]
    end

    subgraph "Protocol Buffers"
        D -- "ForwardMsg" --> E["Navigation Message"]
    end

    subgraph "Frontend (React)"
        E -- "handled by" --> F["AppNavigation.handleNavigation()"]
        F -- "updates state" --> G["AppView"]
        G -- "renders" --> H["SidebarNav / TopNav"]
        H -- "user click" --> I["onPageChange()"]
        I -- "sends" --> J["BackMsg (Rerun)"]
    end

    J -- "triggers" --> A
```
Sources: `lib/streamlit/commands/navigation.py:95-112`(), `frontend/app/src/util/AppNavigation.ts:119-178`(), `frontend/app/src/util/AppNavigation.ts:181-195`(), `frontend/app/src/util/AppNavigation.ts:95-117`(), `lib/streamlit/commands/navigation.py:29-30`()

## Core API Components

### st.Page
The `st.Page` function (aliased as `Page` in the codebase) initializes a `Page` object. It serves as the metadata container for an individual page, including its source (file path, callable, or external URL), title, icon, and URL path [lib/streamlit/navigation/page.py:74-75]().

- **Source Types**: Can be a string path to a `.py` file, a `pathlib.Path`, a Python `Callable`, or an external HTTP/HTTPS URL [lib/streamlit/navigation/page.py:89-103]().
- **Sanitization**: URL paths are automatically sanitized to be URL-safe (lowercase, underscores for spaces, removal of special characters) [lib/streamlit/navigation/page.py:39-53]().
- **URL Path Restrictions**: Nested URL pathnames (e.g., `foo/bar`) are currently not supported and will raise a `StreamlitAPIException` [lib/streamlit/navigation/page.py:56-67]().

Sources: `lib/streamlit/navigation/page.py:39-152`(), `lib/tests/streamlit/navigation/page_test.py:42-52`(), `lib/tests/streamlit/navigation/page_test.py:154-160`()

### st.navigation
The `st.navigation` command defines the structure of the app's navigation menu. It accepts a list of pages or a dictionary mapping section headers to lists of pages [lib/streamlit/commands/navigation.py:95-97]().

- **Positioning**: The menu can be placed in the `"sidebar"`, `"top"`, or `"hidden"` [lib/streamlit/commands/navigation.py:98-98]().
- **Dynamic Routing**: Because `st.navigation` is called within the main script, the available pages can change dynamically based on user input or session state [lib/streamlit/commands/navigation.py:107-109]().
- **Page Resolution**: `st.navigation` returns the `Page` object corresponding to the currently selected page, which must then be executed via its `.run()` method [lib/streamlit/commands/navigation.py:104-106]().
- **`pages/` directory override**: As soon as `st.navigation` is used, the legacy `pages/` directory convention is ignored across all sessions [lib/streamlit/commands/navigation.py:119-120]().

Sources: `lib/streamlit/commands/navigation.py:95-162`(), `lib/tests/streamlit/commands/navigation_test.py:43-70`(), `lib/tests/streamlit/commands/navigation_test.py:128-145`()

## Frontend Implementation

The frontend manages the visual representation of navigation and the browser's URL state.

### AppNavigation Class
The `AppNavigation` class in the frontend is responsible for handling navigation-related messages from the backend, updating the application state, and managing page URL changes [frontend/app/src/util/AppNavigation.ts:53-92]().

- **State Management**: It processes `NewSession` and `Navigation` protobuf messages to update the list of available pages (`appPages`), navigation sections (`navSections`), and the current page's script hash (`currentPageScriptHash`) [frontend/app/src/util/AppNavigation.ts:95-178]().
- **Page Not Found**: If a requested page is not found, `AppNavigation` triggers a `onPageNotFound` callback and sets the current page to the main script [frontend/app/src/util/AppNavigation.ts:181-195]().
- **URL Path Resolution**: It includes logic to find a page by its URL path, handling URL-encoded characters [frontend/app/src/util/AppNavigation.ts:197-212]().

### AppView & SidebarNav
`AppView` is the top-level container that decides whether to show the sidebar or top navigation based on the `navigationPosition` received from the backend.

- **SidebarNav**: A dedicated component rendered within the `ThemedSidebar` that displays the list of pages and sections.
- **NavigationContext**: Provides the `appPages` and `navSections` to all child components, ensuring the UI stays in sync with the backend's page definitions.

### Routing Logic
Streamlit uses a hash-based or path-based routing system. When a user clicks a link in the `SidebarNav`, it triggers an `onPageChange` callback that sends a rerun request to the backend with the new page's script hash.

**Entity Mapping: Python to React**
| Python Entity | Protobuf Field | Frontend Entity |
| :--- | :--- | :--- |
| `st.Page` | `AppPage` | `AppNavigation.appPages` |
| `st.navigation(position="sidebar")` | `Navigation.Position.SIDEBAR` | `SidebarNav` |
| `st.navigation(position="top")` | `Navigation.Position.TOP` | `TopNav` |
| `st.switch_page` | `ForwardMsg.page_not_found` | `AppNavigation.onPageNotFound` |

Sources: `frontend/app/src/util/AppNavigation.ts:53-212`(), `frontend/app/src/util/AppNavigation.test.ts:132-138`(), `frontend/app/src/util/AppNavigation.test.ts:197-205`()

## Detailed Topics

For more in-depth technical information, see the following child pages:

### [Page Configuration & Metadata](#16.1)
Covers the global page settings defined via `st.set_page_config`, including browser tab titles, favicons, and layout modes (centered vs. wide). It explains the `PageConfig` protobuf message and how it interacts with the `SidebarState`.

### [Navigation & Routing](#16.2)
Detailed exploration of the `st.navigation` API, the implementation of `st.switch_page`, and how URL-based routing works. This includes the logic for handling the legacy `pages/` directory vs. the new programmatic API, and how `SidebarNav` handles collapsible sections.

Sources: `lib/streamlit/navigation/page.py`(), `lib/streamlit/commands/navigation.py`(), `frontend/app/src/util/AppNavigation.ts`()

---

# Page: Page Configuration & Metadata

# Page Configuration & Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/st_set_page_config.py](e2e_playwright/st_set_page_config.py)
- [e2e_playwright/st_set_page_config_test.py](e2e_playwright/st_set_page_config_test.py)
- [frontend/lib/src/components/elements/Favicon/Favicon.test.tsx](frontend/lib/src/components/elements/Favicon/Favicon.test.tsx)
- [frontend/lib/src/components/elements/Favicon/Favicon.tsx](frontend/lib/src/components/elements/Favicon/Favicon.tsx)
- [lib/streamlit/commands/logo.py](lib/streamlit/commands/logo.py)
- [lib/streamlit/commands/page_config.py](lib/streamlit/commands/page_config.py)
- [lib/streamlit/runtime/forward_msg_cache.py](lib/streamlit/runtime/forward_msg_cache.py)
- [lib/streamlit/runtime/media_file_manager.py](lib/streamlit/runtime/media_file_manager.py)
- [lib/streamlit/runtime/memory_media_file_storage.py](lib/streamlit/runtime/memory_media_file_storage.py)
- [lib/streamlit/runtime/memory_uploaded_file_manager.py](lib/streamlit/runtime/memory_uploaded_file_manager.py)
- [lib/streamlit/runtime/uploaded_file_manager.py](lib/streamlit/runtime/uploaded_file_manager.py)
- [lib/streamlit/user_info.py](lib/streamlit/user_info.py)
- [lib/tests/delta_generator_test_case.py](lib/tests/delta_generator_test_case.py)
- [lib/tests/exception_capturing_thread.py](lib/tests/exception_capturing_thread.py)
- [lib/tests/streamlit/commands/page_config_test.py](lib/tests/streamlit/commands/page_config_test.py)
- [lib/tests/streamlit/runtime/forward_msg_cache_test.py](lib/tests/streamlit/runtime/forward_msg_cache_test.py)
- [lib/tests/streamlit/runtime/media_file_manager_test.py](lib/tests/streamlit/runtime/media_file_manager_test.py)
- [lib/tests/streamlit/runtime/memory_media_file_storage_test.py](lib/tests/streamlit/runtime/memory_media_file_storage_test.py)
- [lib/tests/streamlit/user_info_test.py](lib/tests/streamlit/user_info_test.py)
- [lib/tests/testutil.py](lib/tests/testutil.py)
- [proto/streamlit/proto/PageConfig.proto](proto/streamlit/proto/PageConfig.proto)

</details>



The Page Configuration system in Streamlit allows developers to define global properties for the application's frontend, such as the browser tab title, favicon, and layout constraints. These settings are primarily managed through the `st.set_page_config` command, which communicates with the frontend via the `PageConfig` protocol buffer.

## 1. The st.set_page_config Command

The `st.set_page_config` function is the primary entry point for configuring page-level metadata. It can be called multiple times; calls are additive, with successive calls overriding only the specified parameters [lib/streamlit/commands/page_config.py:127-132]().

### Configuration Parameters
The command supports several key metadata and layout options:

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `page_title` | `str` | Sets the browser tab title [lib/streamlit/commands/page_config.py:135-143](). |
| `page_icon` | `PageIcon` | Sets the favicon using emojis, Material icons, or images [lib/streamlit/commands/page_config.py:145-178](). |
| `layout` | `Layout` | "centered" (default) or "wide" [lib/streamlit/commands/page_config.py:180-188](). |
| `initial_sidebar_state` | `InitialSideBarState` | "auto", "expanded", "collapsed", or "locked" [lib/streamlit/commands/page_config.py:190-200](). |
| `menu_items` | `MenuItems` | Customizes the "Get help", "Report a bug", and "About" menu items [lib/streamlit/commands/page_config.py:202-229](). |

Sources: [lib/streamlit/commands/page_config.py:127-229]()

## 2. Implementation & Data Flow

When `st.set_page_config` is invoked, it validates the inputs and packages them into a `PageConfig` protobuf message. This message is then enqueued as a `ForwardMsg` to be sent to the frontend.

### Page Icon Processing
The `_get_favicon_string` function handles the complex logic of converting various Python types into a string format the frontend can render [lib/streamlit/commands/page_config.py:71-115]():
1. **Random**: Selects a random emoji from `RANDOM_EMOJIS` [lib/streamlit/commands/page_config.py:83-84]().
2. **Emoji**: If a raw emoji is provided, it is prefixed with `emoji:` [lib/streamlit/commands/page_config.py:87-88]().
3. **Material Icons**: Validates and returns material icon strings (e.g., `:material/thumb_up:`) [lib/streamlit/commands/page_config.py:90-91]().
4. **Images**: Uses `image_to_url` to convert local files or numpy arrays into accessible URLs [lib/streamlit/commands/page_config.py:98-107]().

### Execution Flow: Backend to Frontend
The following diagram illustrates how page configuration travels from the user script to the browser's DOM.

**Diagram: Page Configuration Data Flow**
```mermaid
graph TD
    subgraph "Python Runtime (Backend)"
        A["User Script: st.set_page_config()"] -- calls --> B["commands.page_config.set_page_config()"]
        B -- creates --> C["proto.PageConfig_pb2.PageConfig()"]
        C -- wrapped in --> D["proto.ForwardMsg_pb2.ForwardMsg (page_config_changed)"]
        D -- enqueued via --> E["runtime.scriptrunner_utils.script_run_context.get_script_run_ctx().enqueue()"]
    end

    subgraph "React Application (Frontend)"
        F["ConnectionManager"] -- receives --> G["handleMessage"]
        G -- dispatches to --> H["AppNavigation.handlePageConfigChanged"]
        H -- updates --> I["Document Metadata (title, favicon)"]
        H -- updates --> J["React State (Layout, Sidebar)"]
    end

    E -- "WebSocket (Protobuf)" --> F
```
Sources: [lib/streamlit/commands/page_config.py:127-229](), [lib/streamlit/runtime/scriptrunner_utils/script_run_context.py]()

## 3. Frontend Metadata Management

In the frontend, the `AppNavigation` class is responsible for applying metadata updates. It maintains "sticky" flags (`isPageTitleSet`, `isPageIconSet`) to ensure that once a script sets these values, they persist through the session and aren't accidentally reset by default behaviors.

### Page Title Logic
The page title is derived in a specific order of precedence:
1. Explicitly set via `st.set_page_config(page_title=...)`.
2. Inferred from the current `AppPage` name (from `st.navigation` or the file name).
3. Defaulting to "Streamlit" if no name is available.

### Protocol Buffer Structure
The `PageConfig` message (defined in `PageConfig.proto`) translates Pythonic enums into a structured format for the frontend.

**Diagram: PageConfig Protobuf Entity Mapping**
```mermaid
classDiagram
    class PageConfigProto {
        +string title
        +string favicon
        +Layout layout
        +InitialSideBarState initial_sidebar_state
        +MenuItems menu_items
        +InitialSideBarWidth initial_sidebar_width
    }
    class Layout {
        <<enumeration>>
        CENTERED
        WIDE
        LAYOUT_UNSET
    }
    class InitialSideBarState {
        <<enumeration>>
        AUTO
        EXPANDED
        COLLAPSED
        LOCKED
        SIDEBAR_UNSET
    }
    class MenuItems {
        +string get_help_url
        +string report_a_bug_url
        +string about_section_md
        +bool hide_get_help
        +bool hide_report_a_bug
    }
    class InitialSideBarWidth {
        +int32 pixel_width
    }
    PageConfigProto -- Layout
    PageConfigProto -- InitialSideBarState
    PageConfigProto -- MenuItems
    PageConfigProto -- InitialSideBarWidth
```
Sources: [proto/streamlit/proto/PageConfig.proto](), [lib/streamlit/proto/PageConfig_pb2.py]()

## 4. Interaction with Navigation

Page configuration interacts closely with the Navigation system. When a new session starts or a user navigates between pages in a Multi-Page App (MPA), `AppNavigation.handleNewSession` resets the metadata flags if the `mainScriptHash` has changed.

If `st.navigation` is used, the individual `st.Page` objects can also contribute to metadata:
- **Title**: If `st.set_page_config` hasn't set a title, the frontend uses the `pageName` from the current `AppPage`.
- **Icon**: If `st.set_page_config` hasn't set an icon, the icon defined in `st.Page(icon=...)` is used as the favicon.

## 5. Validation and Error Handling

The backend performs strict validation on layout and sidebar states to prevent runtime frontend crashes:
- **Sidebar State**: Validates that `initial_sidebar_state` is one of the allowed string literals or a positive integer (representing pixel width) [lib/streamlit/commands/page_config.py:298-328]().
- **Layout**: Ensures the layout is either "centered" or "wide" [lib/streamlit/commands/page_config.py:288-296]().
- **Menu Items**: Validates that keys are within the allowed set (`about`, `get help`, `report a bug`) and that URLs are well-formed [lib/streamlit/commands/page_config.py:231-286]().

Sources: [lib/streamlit/commands/page_config.py:231-328]()

---

# Page: Navigation & Routing

# Navigation & Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/__snapshots__/linux/custom_theme_fonts_test/custom_fonts_main_menu[chromium].png](e2e_playwright/__snapshots__/linux/custom_theme_fonts_test/custom_fonts_main_menu[chromium].png)
- [e2e_playwright/__snapshots__/linux/custom_theme_fonts_test/custom_fonts_main_menu[firefox].png](e2e_playwright/__snapshots__/linux/custom_theme_fonts_test/custom_fonts_main_menu[firefox].png)
- [e2e_playwright/__snapshots__/linux/custom_theme_fonts_test/custom_fonts_main_menu[webkit].png](e2e_playwright/__snapshots__/linux/custom_theme_fonts_test/custom_fonts_main_menu[webkit].png)
- [e2e_playwright/__snapshots__/linux/deploy_dialog_test/deploy_dialog[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/deploy_dialog_test/deploy_dialog[dark_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/deploy_dialog_test/deploy_dialog[dark_theme-firefox].png](e2e_playwright/__snapshots__/linux/deploy_dialog_test/deploy_dialog[dark_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/deploy_dialog_test/deploy_dialog[dark_theme-webkit].png](e2e_playwright/__snapshots__/linux/deploy_dialog_test/deploy_dialog[dark_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/deploy_dialog_test/deploy_dialog[light_theme-chromium].png](e2e_playwright/__snapshots__/linux/deploy_dialog_test/deploy_dialog[light_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/deploy_dialog_test/deploy_dialog[light_theme-firefox].png](e2e_playwright/__snapshots__/linux/deploy_dialog_test/deploy_dialog[light_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/deploy_dialog_test/deploy_dialog[light_theme-webkit].png](e2e_playwright/__snapshots__/linux/deploy_dialog_test/deploy_dialog[light_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/main_menu_test/main_menu-auto_rerun-custom-theme[chromium].png](e2e_playwright/__snapshots__/linux/main_menu_test/main_menu-auto_rerun-custom-theme[chromium].png)
- [e2e_playwright/__snapshots__/linux/main_menu_test/main_menu-auto_rerun-custom-theme[firefox].png](e2e_playwright/__snapshots__/linux/main_menu_test/main_menu-auto_rerun-custom-theme[firefox].png)
- [e2e_playwright/__snapshots__/linux/main_menu_test/main_menu-auto_rerun-custom-theme[webkit].png](e2e_playwright/__snapshots__/linux/main_menu_test/main_menu-auto_rerun-custom-theme[webkit].png)
- [e2e_playwright/__snapshots__/linux/main_menu_test/main_menu[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/main_menu_test/main_menu[dark_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/main_menu_test/main_menu[dark_theme-firefox].png](e2e_playwright/__snapshots__/linux/main_menu_test/main_menu[dark_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/main_menu_test/main_menu[dark_theme-webkit].png](e2e_playwright/__snapshots__/linux/main_menu_test/main_menu[dark_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/main_menu_test/main_menu[light_theme-chromium].png](e2e_playwright/__snapshots__/linux/main_menu_test/main_menu[light_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/main_menu_test/main_menu[light_theme-firefox].png](e2e_playwright/__snapshots__/linux/main_menu_test/main_menu[light_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/main_menu_test/main_menu[light_theme-webkit].png](e2e_playwright/__snapshots__/linux/main_menu_test/main_menu[light_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav[dark_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav[dark_theme-firefox].png](e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav[dark_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav[dark_theme-webkit].png](e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav[dark_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav[light_theme-chromium].png](e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav[light_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav[light_theme-firefox].png](e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav[light_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav[light_theme-webkit].png](e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav[light_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav_expanded[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav_expanded[dark_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav_expanded[dark_theme-firefox].png](e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav_expanded[dark_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav_expanded[dark_theme-webkit].png](e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav_expanded[dark_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav_expanded[light_theme-chromium].png](e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav_expanded[light_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav_expanded[light_theme-firefox].png](e2e_playwright/__snapshots__/linux/mpa_v2_basics_test/mpa-sidebar_nav_expanded[light_theme-firefox].png)
- [e2e_playwright/main_menu_test.py](e2e_playwright/main_menu_test.py)
- [e2e_playwright/multipage_apps/mpa_basics.py](e2e_playwright/multipage_apps/mpa_basics.py)
- [e2e_playwright/multipage_apps/mpa_basics_test.py](e2e_playwright/multipage_apps/mpa_basics_test.py)
- [e2e_playwright/multipage_apps/pages/02_page2.py](e2e_playwright/multipage_apps/pages/02_page2.py)
- [e2e_playwright/multipage_apps/pages/06_page_6.py](e2e_playwright/multipage_apps/pages/06_page_6.py)
- [e2e_playwright/multipage_apps_v2/mpa_v2_basics.py](e2e_playwright/multipage_apps_v2/mpa_v2_basics.py)
- [e2e_playwright/multipage_apps_v2/mpa_v2_basics_test.py](e2e_playwright/multipage_apps_v2/mpa_v2_basics_test.py)
- [e2e_playwright/multipage_apps_v2/mpa_v2_page_visibility.py](e2e_playwright/multipage_apps_v2/mpa_v2_page_visibility.py)
- [e2e_playwright/theming/custom_theme_fonts_test.py](e2e_playwright/theming/custom_theme_fonts_test.py)
- [frontend/app/src/components/MainMenu/MainMenu.test.tsx](frontend/app/src/components/MainMenu/MainMenu.test.tsx)
- [frontend/app/src/components/MainMenu/MainMenu.tsx](frontend/app/src/components/MainMenu/MainMenu.tsx)
- [frontend/app/src/components/MainMenu/mainMenuTestHelpers.ts](frontend/app/src/components/MainMenu/mainMenuTestHelpers.ts)
- [frontend/app/src/components/MainMenu/styled-components.ts](frontend/app/src/components/MainMenu/styled-components.ts)
- [frontend/app/src/components/StreamlitDialog/DeployDialog/DeployDialog.tsx](frontend/app/src/components/StreamlitDialog/DeployDialog/DeployDialog.tsx)
- [frontend/app/src/components/StreamlitDialog/DeployDialog/DeployListElement.tsx](frontend/app/src/components/StreamlitDialog/DeployDialog/DeployListElement.tsx)
- [frontend/app/src/components/StreamlitDialog/DeployDialog/DeployModal.tsx](frontend/app/src/components/StreamlitDialog/DeployDialog/DeployModal.tsx)
- [frontend/app/src/components/StreamlitDialog/DeployDialog/styled-components.tsx](frontend/app/src/components/StreamlitDialog/DeployDialog/styled-components.tsx)
- [frontend/app/src/util/AppNavigation.test.ts](frontend/app/src/util/AppNavigation.test.ts)
- [frontend/app/src/util/AppNavigation.ts](frontend/app/src/util/AppNavigation.ts)
- [lib/streamlit/commands/navigation.py](lib/streamlit/commands/navigation.py)
- [lib/streamlit/navigation/page.py](lib/streamlit/navigation/page.py)
- [lib/tests/streamlit/commands/navigation_test.py](lib/tests/streamlit/commands/navigation_test.py)
- [lib/tests/streamlit/elements/link_button_test.py](lib/tests/streamlit/elements/link_button_test.py)
- [lib/tests/streamlit/elements/page_link_test.py](lib/tests/streamlit/elements/page_link_test.py)
- [lib/tests/streamlit/navigation/page_test.py](lib/tests/streamlit/navigation/page_test.py)
- [lib/tests/streamlit/toast_test.py](lib/tests/streamlit/toast_test.py)
- [lib/tests/streamlit/typing/navigation_types.py](lib/tests/streamlit/typing/navigation_types.py)

</details>



The Navigation and Routing system in Streamlit manages how users move between different pages of a multi-page application (MPA). This includes the modern `st.navigation` API, legacy `pages/` directory conventions, URL synchronization, and the rendering of navigation UI components in the sidebar or top header.

## Overview

Streamlit's navigation architecture transitioned from a purely file-system-based approach to a programmatic approach using `st.navigation` and `st.Page`. In the modern system, the entrypoint script acts as a router that executes on every rerun, determining which sub-page to render based on the current URL or session state [lib/streamlit/commands/navigation.py:98-106]().

### Key Components
- **`st.Page`**: Encapsulates page metadata (title, icon, URL path) and its source (file, callable, or external URL) [lib/streamlit/navigation/page.py:74-103]().
- **`st.navigation`**: Defines the app's structure and returns the currently active page [lib/streamlit/commands/navigation.py:94-106]().
- **`PagesManager`**: Backend utility that manages the registry of available pages and their script hashes [lib/streamlit/runtime/pages_manager.py]() (not shown in provided files, but inferred from usage in [lib/streamlit/commands/navigation.py:32-36]()).
- **`SidebarNav`**: Frontend React component that renders the list of pages in the sidebar. (Not shown in provided files, but inferred from usage in [e2e_playwright/multipage_apps/mpa_basics_test.py:46-47]()).
- **`AppNavigation`**: Frontend utility for handling URL updates and browser history synchronization [frontend/app/src/util/AppNavigation.ts:53-54]().

## Data Flow: Page Selection to Execution

When a user selects a page, the frontend updates the URL hash or pathname. This triggers a rerun where the backend identifies the requested page and executes its source.

### Navigation Logic Diagram
This diagram shows the relationship between the user's action and the backend execution flow.

"Navigation Execution Flow"
```mermaid
graph TD
    User["User Clicks PageLink/SidebarNav"] --> FE_Nav["AppNavigation.ts: onPageChange"]
    FE_Nav --> URL_Update["Update window.location"]
    URL_Update --> WS_Msg["BackMsg: rerun (with page_script_hash)"]
    WS_Msg --> ScriptRunner["ScriptRunner.py"]
    ScriptRunner --> Entrypoint["Run main_script.py"]
    Entrypoint --> st_nav["st.navigation(pages)"]
    st_nav --> PM["PagesManager: get_active_page()"]
    PM --> ReturnPage["Return StreamlitPage Object"]
    ReturnPage --> PageRun["page.run()"]
    PageRun --> ExecSource["Execute File or Callable"]
```
Sources: [frontend/app/src/util/AppNavigation.ts:78-80](), [lib/streamlit/commands/navigation.py:94-106](), [lib/streamlit/navigation/page.py:165-175]()

## The `st.navigation` API

The `st.navigation` function is the central authority for app structure. It accepts a list of `st.Page` objects or a dictionary mapping section headers to lists of pages [lib/streamlit/commands/navigation.py:124-134]().

### Page Sanitization and Hashing
Every page is assigned a `page_script_hash`. For file-based pages, this is derived from the file path. For callable-based pages, it is generated based on the function's module and name [lib/streamlit/navigation/page.py:200-210](). URL paths are sanitized to ensure they are URL-safe by converting to lowercase and replacing whitespace/special characters with underscores [lib/streamlit/navigation/page.py:39-53]().

### Component Mapping: Backend to Frontend
This diagram bridges the Python API definitions to the Protobuf messages and React components.

"Navigation Entity Mapping"
```mermaid
graph LR
    subgraph "Python API (Backend)"
        P["st.Page (lib/streamlit/navigation/page.py)"] -- "converts to" --> PMsg["AppPage Proto (proto/streamlit/proto/AppPage.proto)"]
        N["st.navigation (lib/streamlit/commands/navigation.py)"] -- "broadcasts" --> NMsg["Navigation Proto (proto/streamlit/proto/Navigation.proto)"]
    end

    subgraph "Protobuf (Transport)"
        PMsg --> FMsg["ForwardMsg (proto/streamlit/proto/ForwardMsg.proto)"]
        NMsg --> FMsg
    end

    subgraph "React (Frontend)"
        FMsg -- "NavigationContext" --> SNav["SidebarNav (frontend/app/src/components/SidebarNav)"]
        FMsg -- "NavigationContext" --> TNav["MainMenu (frontend/app/src/components/MainMenu/MainMenu.tsx)"]
        SNav -- "renders" --> PLink["PageLink (frontend/app/src/components/PageLink)"]
    end
```
Sources: [lib/streamlit/commands/navigation.py:47-62](), [lib/streamlit/navigation/page.py:74-75](), [frontend/app/src/components/MainMenu/MainMenu.tsx:51-52](), [frontend/app/src/util/AppNavigation.ts:20-23]()

## Frontend Implementation

### Navigation Context
The frontend maintains a `NavigationContext` which provides:
- `appPages`: A list of all available pages [frontend/app/src/util/AppNavigation.ts:30-30]().
- `currentPageScriptHash`: The hash of the page currently being executed [frontend/app/src/util/AppNavigation.ts:31-31]().
- `navSections`: Grouped pages for rendering headers [frontend/app/src/util/AppNavigation.ts:32-32]().

### Sidebar Navigation (`SidebarNav`)
The `SidebarNav` component is responsible for rendering the navigation tree in the sidebar. It handles:
- **Section Headers**: Rendering Markdown-formatted labels for page groups [lib/streamlit/commands/navigation.py:134-134]().
- **Expansion/Collapse**: Managing the "View More" logic when many pages are present [lib/streamlit/commands/navigation.py:157-175]().
- **Page Links**: Rendering individual `<a>` tags that prevent default browser behavior and trigger internal Streamlit navigation. (Inferred from [e2e_playwright/multipage_apps/mpa_basics_test.py:52-53]()).

### URL Routing
Streamlit supports two URL styles for multi-page apps:
1.  **Path-based**: `https://app.streamlit.app/page_name` (Standard for deployed apps).
2.  **Query-based**: `https://localhost:8501/?page=page_name` (Often used in local development or specific configurations).

The `AppNavigation` utility parses these URLs and synchronizes them with the `AppSession` on the backend [frontend/app/src/util/AppNavigation.ts:156-163]().

## Programmatic Page Switching

Users can trigger navigation programmatically using `st.switch_page(page)`. 

- **Validation**: The backend validates that the target page exists in the `PagesManager` registry. (Inferred from `PagesManager` usage in [lib/streamlit/commands/navigation.py:32-36]()).
- **Execution**: Instead of an immediate jump, `st.switch_page` sends a `BackMsg` to the server to request a rerun with the new page's script hash, and then raises a `RerunException` to stop the current script execution [e2e_playwright/multipage_apps/mpa_basics_test.py:155-157]().

## Multi-Page Structure Conventions

| Feature | Legacy (`pages/` dir) | Modern (`st.navigation`) |
| :--- | :--- | :--- |
| **Declaration** | Automatic based on file system | Manual in entrypoint script [lib/streamlit/commands/navigation.py:101-106]() |
| **Dynamic Nav** | Not supported | Supported (change list of pages based on logic) [lib/streamlit/commands/navigation.py:113-114]() |
| **Ordering** | Filename prefixes (e.g., `01_`) | List order in code [lib/streamlit/commands/navigation.py:126-127]() |
| **Icons** | Emoji in filename | `icon` parameter in `st.Page` [lib/streamlit/navigation/page.py:126-127]() |
| **Grouping** | Not supported | Dictionary keys in `st.navigation` [lib/streamlit/commands/navigation.py:130-134]() |

Sources: [lib/streamlit/commands/navigation.py:98-114](), [lib/streamlit/navigation/page.py:62-111]()

---

# Page: Connections & Secrets

# Connections & Secrets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/custom_components/components-e2e-requirements.txt](e2e_playwright/custom_components/components-e2e-requirements.txt)
- [e2e_playwright/lazy_loaded_modules.py](e2e_playwright/lazy_loaded_modules.py)
- [e2e_playwright/lazy_loaded_modules_test.py](e2e_playwright/lazy_loaded_modules_test.py)
- [lib/streamlit/connections/__init__.py](lib/streamlit/connections/__init__.py)
- [lib/streamlit/connections/base_connection.py](lib/streamlit/connections/base_connection.py)
- [lib/streamlit/connections/snowflake_connection.py](lib/streamlit/connections/snowflake_connection.py)
- [lib/streamlit/connections/sql_connection.py](lib/streamlit/connections/sql_connection.py)
- [lib/streamlit/connections/util.py](lib/streamlit/connections/util.py)
- [lib/streamlit/elements/__init__.py](lib/streamlit/elements/__init__.py)
- [lib/streamlit/elements/lib/__init__.py](lib/streamlit/elements/lib/__init__.py)
- [lib/streamlit/runtime/connection_factory.py](lib/streamlit/runtime/connection_factory.py)
- [lib/streamlit/runtime/secrets.py](lib/streamlit/runtime/secrets.py)
- [lib/streamlit/watcher/__init__.py](lib/streamlit/watcher/__init__.py)
- [lib/streamlit/watcher/event_based_path_watcher.py](lib/streamlit/watcher/event_based_path_watcher.py)
- [lib/streamlit/watcher/local_sources_watcher.py](lib/streamlit/watcher/local_sources_watcher.py)
- [lib/streamlit/watcher/path_watcher.py](lib/streamlit/watcher/path_watcher.py)
- [lib/streamlit/watcher/polling_path_watcher.py](lib/streamlit/watcher/polling_path_watcher.py)
- [lib/streamlit/watcher/util.py](lib/streamlit/watcher/util.py)
- [lib/tests/__init__.py](lib/tests/__init__.py)
- [lib/tests/streamlit/connections/base_connection_test.py](lib/tests/streamlit/connections/base_connection_test.py)
- [lib/tests/streamlit/connections/snowflake_connection_test.py](lib/tests/streamlit/connections/snowflake_connection_test.py)
- [lib/tests/streamlit/connections/sql_connection_test.py](lib/tests/streamlit/connections/sql_connection_test.py)
- [lib/tests/streamlit/connections/util_test.py](lib/tests/streamlit/connections/util_test.py)
- [lib/tests/streamlit/runtime/connection_factory_test.py](lib/tests/streamlit/runtime/connection_factory_test.py)
- [lib/tests/streamlit/runtime/secrets_test.py](lib/tests/streamlit/runtime/secrets_test.py)
- [lib/tests/streamlit/watcher/event_based_path_watcher_test.py](lib/tests/streamlit/watcher/event_based_path_watcher_test.py)
- [lib/tests/streamlit/watcher/local_sources_watcher_test.py](lib/tests/streamlit/watcher/local_sources_watcher_test.py)
- [lib/tests/streamlit/watcher/path_watcher_test.py](lib/tests/streamlit/watcher/path_watcher_test.py)
- [lib/tests/streamlit/watcher/polling_path_watcher_test.py](lib/tests/streamlit/watcher/polling_path_watcher_test.py)
- [lib/tests/streamlit/watcher/test_data/__init__.py](lib/tests/streamlit/watcher/test_data/__init__.py)
- [lib/tests/streamlit/watcher/test_data/dummy_module1.py](lib/tests/streamlit/watcher/test_data/dummy_module1.py)
- [lib/tests/streamlit/watcher/test_data/dummy_module2.py](lib/tests/streamlit/watcher/test_data/dummy_module2.py)
- [lib/tests/streamlit/watcher/util_test.py](lib/tests/streamlit/watcher/util_test.py)

</details>



The Connections and Secrets system provides a standardized way for Streamlit applications to securely manage credentials and interact with external data sources. It consists of a high-level `st.connection` API for managing data lifecycles and a robust secrets management layer that integrates with local development and cloud deployments.

### System Overview

The architecture bridges user-defined configurations in `secrets.toml` to live connection objects managed by the Streamlit runtime.

**Data Source Integration Flow**

```mermaid
graph TD
    subgraph "Configuration Space"
        S[".streamlit/secrets.toml"]
        E["Environment Variables"]
    end

    subgraph "Streamlit Runtime"
        SF["connection_factory"]
        SM["Secrets Singleton"]
        CR["@st.cache_resource"]
    end

    subgraph "Connection Entities"
        BC["BaseConnection Implementation"]
        SQL["SQLConnection"]
        SFC["SnowflakeConnection"]
    end

    S --> SM
    E --> SM
    SM --> SF
    SF --> BC
    BC --> SQL
    BC --> SFC
    SF -- "uses" --> CR
```

**Sources:** [lib/streamlit/runtime/connection_factory.py:37-47](), [lib/streamlit/runtime/secrets.py:146-152]()

---

## Connection API & Built-in Connectors

The `st.connection` API is the primary entry point for data access. It utilizes a `connection_factory` to instantiate and manage the lifecycle of connection objects. These objects are automatically cached using `st.cache_resource` logic to ensure that expensive connection setups (like creating a SQLAlchemy Engine) are not repeated on every script rerun.

### Key Components
- **`BaseConnection`**: An abstract base class [lib/streamlit/connections/base_connection.py:28-52]() that defines the interface for all connectors. It provides built-in support for secret lookup via `self._secrets` [lib/streamlit/connections/base_connection.py:112-128]() and automatic reset triggers when secrets change [lib/streamlit/connections/base_connection.py:97-110]().
- **Built-in Connectors**: Streamlit provides several first-party implementations:
    - `SQLConnection`: Manages SQLAlchemy engines for RDBMS access [lib/streamlit/connections/sql_connection.py:55-90]().
    - `SnowflakeConnection`: Provides high-performance access to Snowflake, including Snowpark support [lib/streamlit/connections/snowflake_connection.py:57-64]().
    - `SnowparkConnection`: (Deprecated in favor of `SnowflakeConnection`) A dedicated connector for Snowflake Snowpark [lib/streamlit/runtime/connection_factory.py:45-50]().
- **Connection Factory**: The `connection_factory` function [lib/streamlit/runtime/connection_factory.py:144-213]() handles the discovery of connection classes, either by shorthand names (e.g., `"sql"`) or full module paths.

For details, see [Connection API & Built-in Connectors](#17.1).

**Sources:** [lib/streamlit/connections/base_connection.py:28-110](), [lib/streamlit/runtime/connection_factory.py:42-50](), [lib/streamlit/connections/sql_connection.py:55-56](), [lib/streamlit/runtime/connection_factory.py:144-213]()

---

## Secrets Management

Streamlit's secrets management allows developers to store sensitive information like API keys and database passwords outside of the application code.

### Architecture and Behavior
- **`Secrets` Class**: A singleton [lib/streamlit/runtime/secrets.py:156-160]() that acts as a dictionary-like interface to configuration data. It supports both item access `st.secrets["db_password"]` and attribute access `st.secrets.db_password` [lib/streamlit/runtime/secrets.py:129-141]().
- **Loading Logic**: Secrets are loaded from `.streamlit/secrets.toml` or from environment variables [lib/streamlit/runtime/secrets.py:441-450]().
- **Security**: The `Secrets` object is designed to prevent accidental leakage in logs or tracebacks by providing a custom `__repr__` that hides values when the runtime is active [lib/streamlit/runtime/secrets.py:381-390]().
- **Hot Reloading**: The system uses a `path_watcher` (specifically `EventBasedPathWatcher` or `PollingPathWatcher`) to monitor changes to the `secrets.toml` file. When changes occur, it triggers a `file_change_listener` signal [lib/streamlit/runtime/secrets.py:172-173](), which causes associated connections to call `reset()` [lib/streamlit/connections/base_connection.py:97-110](). The `LocalSourcesWatcher` also plays a role in watching relevant files for changes [lib/streamlit/watcher/local_sources_watcher.py:51-59]().

**Secrets Loading Hierarchy**

```mermaid
graph TD
    subgraph "st.secrets Access"
        AttrDict["AttrDict (Nested Access)"]
    end

    subgraph "Sources"
        TOML[".streamlit/secrets.toml"]
        ENV["Environment Variables"]
        SIS["Snowflake in Streamlit (SiS) Tokens"]
    end

    subgraph "Logic (runtime/secrets.py)"
        Load["_load_secrets_file()"]
        Singleton["secrets_singleton"]
    end

    TOML --> Load
    ENV --> Singleton
    SIS --> Singleton
    Load --> Singleton
    Singleton --> AttrDict
```

For details, see [Secrets Management & File Watching](#17.2).

**Sources:** [lib/streamlit/runtime/secrets.py:129-141](), [lib/streamlit/runtime/secrets.py:156-173](), [lib/streamlit/runtime/secrets.py:441-450](), [lib/streamlit/connections/base_connection.py:97-110](), [lib/streamlit/watcher/local_sources_watcher.py:51-59]()

---

## Connection Factory & Caching

The `connection_factory` acts as the bridge between the user-facing `st.connection` and the internal caching mechanisms.

| Feature | Implementation Detail |
| :--- | :--- |
| **Caching** | Uses `cache_resource` internally to persist connection instances [lib/streamlit/runtime/connection_factory.py:111-117](). |
| **Scoping** | Supports `global` (default) or `session` scope for connection persistence [lib/streamlit/runtime/connection_factory.py:101-106](). |
| **Cleanup** | Automatically calls `connection.close()` when a connection is evicted from cache or the session ends [lib/streamlit/runtime/connection_factory.py:108-117](). |
| **Type Discovery** | Resolves strings like `"sql"` to `SQLConnection` or imports custom classes via string paths [lib/streamlit/runtime/connection_factory.py:127-131](). |

**Sources:** [lib/streamlit/runtime/connection_factory.py:66-120](), [lib/streamlit/runtime/connection_factory.py:127-131]()

---

# Page: Connection API & Built-in Connectors

# Connection API & Built-in Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/streamlit/connections/__init__.py](lib/streamlit/connections/__init__.py)
- [lib/streamlit/connections/base_connection.py](lib/streamlit/connections/base_connection.py)
- [lib/streamlit/connections/snowflake_connection.py](lib/streamlit/connections/snowflake_connection.py)
- [lib/streamlit/connections/sql_connection.py](lib/streamlit/connections/sql_connection.py)
- [lib/streamlit/connections/util.py](lib/streamlit/connections/util.py)
- [lib/streamlit/runtime/connection_factory.py](lib/streamlit/runtime/connection_factory.py)
- [lib/tests/streamlit/connections/base_connection_test.py](lib/tests/streamlit/connections/base_connection_test.py)
- [lib/tests/streamlit/connections/snowflake_connection_test.py](lib/tests/streamlit/connections/snowflake_connection_test.py)
- [lib/tests/streamlit/connections/sql_connection_test.py](lib/tests/streamlit/connections/sql_connection_test.py)
- [lib/tests/streamlit/connections/util_test.py](lib/tests/streamlit/connections/util_test.py)
- [lib/tests/streamlit/runtime/connection_factory_test.py](lib/tests/streamlit/runtime/connection_factory_test.py)

</details>



The Streamlit Connection API provides a standardized interface for connecting Streamlit apps to data stores and APIs. It handles credential management via `st.secrets`, provides built-in caching for query results, and manages the lifecycle of the underlying connection objects.

## BaseConnection Interface

The `BaseConnection` class is the abstract base class for all Streamlit connections. It defines the core lifecycle and configuration logic used by both first-party and third-party connectors.

### Implementation Details
- **Initialization**: When a connection is created, it is assigned a unique `_connection_instance_id` using `uuid.uuid4()` [lib/streamlit/connections/base_connection.py:75]().
- **Secrets Integration**: The class automatically binds to a section in `secrets.toml` corresponding to its `connection_name`. It looks for secrets under `[connections.<connection_name>]` [lib/streamlit/connections/base_connection.py:112-128]().
- **Automatic Reset**: `BaseConnection` listens for changes to the secrets file. If the specific section for a connection is modified, the connection calls `self.reset()`, which clears the internal `_raw_instance` [lib/streamlit/connections/base_connection.py:97-109]().
- **Proxying**: It implements `__getattribute__` to provide helpful error messages if a user tries to access a method that exists on the underlying driver but not on the Streamlit connection wrapper [lib/streamlit/connections/base_connection.py:85-93]().

### Data Flow: Connection Lifecycle
The following diagram illustrates how a connection is initialized and how it interacts with the underlying driver instance.

**Connection Instance Management**
```mermaid
sequenceDiagram
    participant App as "Streamlit App"
    participant CF as "connection_factory"
    participant BC as "BaseConnection Subclass"
    participant Driver as "External Driver (e.g. Engine/Session)"

    App->>CF: st.connection("my_db", type="sql")
    CF->>BC: __init__(connection_name="my_db")
    BC->>BC: _secrets.get("connections.my_db")
    BC->>BC: _connect(**kwargs)
    BC->>Driver: Initialize Driver
    Driver-->>BC: Return Raw Instance
    BC-->>CF: Return Connection Object
    CF-->>App: Return Cached Connection
    
    Note over BC, Driver: On secrets.toml change
    BC->>BC: reset()
    BC->>BC: _raw_instance = None
```
Sources: [lib/streamlit/connections/base_connection.py:54-81](), [lib/streamlit/runtime/connection_factory.py:66-120]()

---

## Connection Factory

The `connection_factory` function (exposed as `st.connection`) is the entry point for creating connections. It uses a registry of first-party connectors and supports loading third-party connectors via module strings.

### Key Functions
- `connection_factory(...)`: The main API. It resolves the connection class and delegates to `_create_connection` [lib/streamlit/runtime/connection_factory.py:144-218]().
- `_create_connection(...)`: This function wraps the connection instantiation in `@st.cache_resource`. This ensures that connection objects (which are often heavy or hold sockets) are persisted across script runs [lib/streamlit/runtime/connection_factory.py:66-120]().
- `_get_first_party_connection(...)`: Maps shorthand strings like `"sql"` or `"snowflake"` to their respective classes [lib/streamlit/runtime/connection_factory.py:127-141]().

### First-Party Registry
| Shorthand | Class |
| :--- | :--- |
| `sql` | `SQLConnection` |
| `snowflake` | `SnowflakeConnection` |
| `snowpark` | `SnowparkConnection` (Deprecated) |
| `snowflake-callers-rights` | `SnowflakeCallersRightsConnection` |

Sources: [lib/streamlit/runtime/connection_factory.py:40-44](), [lib/streamlit/runtime/connection_factory.py:144-218]()

---

## Built-in Connectors

### SQLConnection
`SQLConnection` uses SQLAlchemy to connect to any database supported by SQLAlchemy dialects.

- **Engine Management**: It wraps a SQLAlchemy `Engine` as its `_instance` [lib/streamlit/connections/sql_connection.py:58]().
- **Query Method**: The `.query()` method uses `pandas.read_sql` and wraps it in `@st.cache_data` [lib/streamlit/connections/sql_connection.py:29]().
- **Configuration**: It can take a full `url` or construct one from individual parameters (`dialect`, `username`, `host`, etc.) provided in `secrets.toml` [lib/streamlit/connections/sql_connection.py:44-54]().

Sources: [lib/streamlit/connections/sql_connection.py:58-167]()

### SnowflakeConnection
Provides integration with the Snowflake Python Connector.

- **SiS Integration**: Detects if it is running inside "Streamlit in Snowflake" (SiS) using `running_in_sis()` and automatically uses `get_active_session()` if available [lib/streamlit/connections/snowflake_connection.py:28](), [lib/streamlit/connections/snowflake_connection.py:228-232]().
- **Retry Logic**: Implements robust retries using `tenacity` specifically for the `08001` SQLState (connection not established) [lib/streamlit/connections/snowflake_connection.py:48](), [lib/streamlit/connections/snowflake_connection.py:126-140]().
- **Caching**: The `.query()` method modifies its `__qualname__` dynamically to ensure that caches are scoped per connection name and TTL, preventing collisions between different Snowflake connections in the same app [lib/streamlit/connections/snowflake_connection.py:157-164]().

Sources: [lib/streamlit/connections/snowflake_connection.py:57-164]()

### SnowparkConnection (Deprecated)
The `snowpark` connection type was removed in favor of the `snowflake` connection. Attempting to use `type="snowpark"` will raise a `StreamlitAPIException` with a message guiding the user to use `type="snowflake"` instead [lib/streamlit/runtime/connection_factory.py:45-50](), [lib/streamlit/runtime/connection_factory.py:127-132]().

Sources: [lib/streamlit/runtime/connection_factory.py:45-50](), [lib/streamlit/runtime/connection_factory.py:127-132]()

---

## Connection Caching & Scoping

Streamlit connections use a two-tier caching strategy to ensure performance and correctness.

1. **Resource Caching**: The connection object itself is cached via `cache_resource` in `connection_factory.py`. This prevents the app from re-establishing a database handshake on every rerun [lib/streamlit/runtime/connection_factory.py:111-119]().
2. **Data Caching**: Methods like `.query()` use `cache_data` to store the results of SQL executions [lib/streamlit/connections/sql_connection.py:33](), [lib/streamlit/connections/snowflake_connection.py:30]().

### Cache Scoping Logic
To prevent different connection instances from sharing the same cache for the same SQL string, the API uses a "qualname hack":
- The internal `_query` function's `__qualname__` is modified to include the `connection_name` and the `ttl` [lib/streamlit/connections/snowflake_connection.py:160]().
- This ensures that `st.connection("db1").query("SELECT 1")` and `st.connection("db2").query("SELECT 1")` result in different cache entries.

**Code Entity Mapping: Caching Hierarchy**
```mermaid
graph TD
    subgraph "Code Entity Space"
        CF["connection_factory()"]
        CR["@cache_resource"]
        CD["@cache_data"]
        BC["BaseConnection._instance"]
        SQ["SQLConnection.query()"]
        SFC["SnowflakeConnection.query()"]
    end

    subgraph "Logic Space"
        CONN_OBJ["Connection Object (The Handle)"]
        DATA_RES["Query Results (The Data)"]
    end

    CF -- "uses" --> CR
    CR -- "persists" --> CONN_OBJ
    CONN_OBJ -- "holds" --> BC
    SQ -- "uses" --> CD
    SFC -- "uses" --> CD
    CD -- "persists" --> DATA_RES
```
Sources: [lib/streamlit/runtime/connection_factory.py:111-119](), [lib/streamlit/connections/snowflake_connection.py:153-164](), [lib/streamlit/connections/sql_connection.py:33](), [lib/streamlit/connections/snowflake_connection.py:30]()

---

## Configuration Precedence

When initializing a connection, Streamlit merges configuration from three sources in decreasing order of priority:
1. **Kwargs**: Arguments passed directly to `st.connection(..., param=value)` [lib/streamlit/connections/sql_connection.py:178-180]().
2. **Secrets**: Values defined in `.streamlit/secrets.toml` [lib/streamlit/connections/base_connection.py:112-128]().
3. **Default Config**: Internal defaults or environment-specific configuration (e.g., SnowSQL config files) [lib/streamlit/connections/util.py:58-85]().

**Configuration Resolution**
```mermaid
graph TD
    subgraph "Source Space"
        K["st.connection(..., **kwargs)"]
        S["secrets.toml [connections.name]"]
        E["Environment / Driver Defaults (e.g., SnowSQL config)"]
    end

    subgraph "Code Entity: BaseConnection"
        ATTR["self._secrets"]
        KW["self._kwargs"]
        CONN["_connect()"]
    end

    K --> KW
    S --> ATTR
    KW --> CONN
    ATTR --> CONN
    E --> CONN
    
    Note right of CONN: Logic in SQLConnection._connect or SnowflakeConnection._connect
```
Sources: [lib/streamlit/connections/base_connection.py:112-128](), [lib/streamlit/connections/sql_connection.py:178-180](), [lib/streamlit/connections/util.py:58-85]()

---

# Page: Secrets Management & File Watching

# Secrets Management & File Watching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/custom_components/components-e2e-requirements.txt](e2e_playwright/custom_components/components-e2e-requirements.txt)
- [e2e_playwright/lazy_loaded_modules.py](e2e_playwright/lazy_loaded_modules.py)
- [e2e_playwright/lazy_loaded_modules_test.py](e2e_playwright/lazy_loaded_modules_test.py)
- [lib/streamlit/elements/__init__.py](lib/streamlit/elements/__init__.py)
- [lib/streamlit/elements/lib/__init__.py](lib/streamlit/elements/lib/__init__.py)
- [lib/streamlit/runtime/secrets.py](lib/streamlit/runtime/secrets.py)
- [lib/streamlit/watcher/__init__.py](lib/streamlit/watcher/__init__.py)
- [lib/streamlit/watcher/event_based_path_watcher.py](lib/streamlit/watcher/event_based_path_watcher.py)
- [lib/streamlit/watcher/local_sources_watcher.py](lib/streamlit/watcher/local_sources_watcher.py)
- [lib/streamlit/watcher/path_watcher.py](lib/streamlit/watcher/path_watcher.py)
- [lib/streamlit/watcher/polling_path_watcher.py](lib/streamlit/watcher/polling_path_watcher.py)
- [lib/streamlit/watcher/util.py](lib/streamlit/watcher/util.py)
- [lib/tests/__init__.py](lib/tests/__init__.py)
- [lib/tests/streamlit/runtime/secrets_test.py](lib/tests/streamlit/runtime/secrets_test.py)
- [lib/tests/streamlit/watcher/event_based_path_watcher_test.py](lib/tests/streamlit/watcher/event_based_path_watcher_test.py)
- [lib/tests/streamlit/watcher/local_sources_watcher_test.py](lib/tests/streamlit/watcher/local_sources_watcher_test.py)
- [lib/tests/streamlit/watcher/path_watcher_test.py](lib/tests/streamlit/watcher/path_watcher_test.py)
- [lib/tests/streamlit/watcher/polling_path_watcher_test.py](lib/tests/streamlit/watcher/polling_path_watcher_test.py)
- [lib/tests/streamlit/watcher/test_data/__init__.py](lib/tests/streamlit/watcher/test_data/__init__.py)
- [lib/tests/streamlit/watcher/test_data/dummy_module1.py](lib/tests/streamlit/watcher/test_data/dummy_module1.py)
- [lib/tests/streamlit/watcher/test_data/dummy_module2.py](lib/tests/streamlit/watcher/test_data/dummy_module2.py)
- [lib/tests/streamlit/watcher/util_test.py](lib/tests/streamlit/watcher/util_test.py)

</details>



Streamlit provides a built-in mechanism for managing sensitive information like API keys and database credentials through the `st.secrets` API. This system allows developers to separate code from configuration, supporting both local development via TOML files and cloud-based environments via environment variables or specialized secret stores.

## Overview and File Format

Secrets are primarily stored in a `secrets.toml` file located in the `.streamlit/` directory of a project [lib/streamlit/runtime/secrets.py:47-51](). The file uses standard TOML syntax to define key-value pairs and nested sections.

### Data Mapping
1.  **Top-level keys**: These are automatically added to `os.environ` when the secrets are loaded [lib/streamlit/runtime/secrets.py:181-185]().
2.  **Sections**: Defined using `[section_name]`, these create nested structures accessible via dot notation or dictionary keys [lib/streamlit/runtime/secrets.py:146-149]().

## The Secrets Class

The `Secrets` class is the core engine for secrets management. It implements the `Mapping` interface and provides attribute-based access to values [lib/streamlit/runtime/secrets.py:214-216]().

### Key Components
- **`secrets_singleton`**: A global instance of the `Secrets` class used by the `st.secrets` proxy [lib/streamlit/runtime/secrets.py:461-463]().
- **`AttrDict`**: A wrapper around standard dictionaries that enables dot-notation access for nested secrets (e.g., `st.secrets.db.password`) [lib/streamlit/runtime/secrets.py:109-154]().
- **File Watcher**: The system integrates with `streamlit.watcher.path_watcher` to detect changes to `secrets.toml` at runtime and reload values without restarting the server [lib/streamlit/runtime/secrets.py:347-353]().

### Runtime Secrets Loading Flow
The following diagram illustrates how `st.secrets` resolves values from various sources.

**Secrets Resolution Logic**
```mermaid
graph TD
    A["AppScript (e.g., st.secrets['key'])"] --> B["Secrets.get() / Secrets.__getitem__()"];
    B --> C{"Is secrets_cache loaded?"};
    C -- "No" --> D["Secrets._load()"];
    D --> E["1. Check os.environ"];
    E --> F["2. Check config.get_option('streamlit.secretStr')"];
    F --> G["3. Check config.get_option('global.secretsFile')"];
    G --> H["Parse TOML file(s)"];
    H --> I["Populate _secrets (internal cache)"];
    I --> J["Install file watchers"];
    J --> K["Return value"];
    C -- "Yes" --> K;
    K --> A;
```
Sources: [lib/streamlit/runtime/secrets.py:214-340](), [lib/streamlit/runtime/secrets.py:410-440]()

## Connection Integration

Secrets management is deeply integrated with the `st.connection` API. When a connection is initialized, it automatically looks for a corresponding section in `st.secrets` based on the connection name.

### Automatic Credential Loading
When calling `st.connection("my_db", type="sql")`, the system looks for a secret block defined as `[connections.my_db]` [lib/streamlit/connections/base_connection.py:65-67]().

1.  **`BaseConnection._secrets`**: This property retrieves the specific sub-section of secrets assigned to that connection instance [lib/streamlit/connections/base_connection.py:112-129]().
2.  **Credential Merging**: Specific connectors like `SQLConnection` or `SnowflakeConnection` merge these secrets with keyword arguments provided in the function call [lib/streamlit/connections/sql_connection.py:72-84]().

**Entity Association: Connections and Secrets**
```mermaid
graph LR
    subgraph "Code Entity Space"
        Factory[connection_factory] -- "instantiates" --> ConnClass[SQLConnection]
        ConnClass[SQLConnection] -- "inherits" --> Base[BaseConnection]
        Base[BaseConnection] -- "calls" --> SecretsRef[_secrets]
    end

    subgraph "Natural Language / Configuration Space"
        TOML[[connections.my_db]] -- "defines" --> Creds[Credentials]
        Creds[Credentials] -- "mapped to" --> SecretsRef[_secrets]
    end
```
Sources: [lib/streamlit/runtime/connection_factory.py:66-84](), [lib/streamlit/connections/base_connection.py:112-129](), [lib/streamlit/connections/sql_connection.py:55-70]()

## File Watching Mechanisms

Streamlit employs file watchers to automatically detect changes in relevant files (like `secrets.toml` or Python source files) and trigger reruns or reloads. There are two primary implementations: `EventBasedPathWatcher` and `PollingPathWatcher`.

### `local_sources_watcher.py`

The `LocalSourcesWatcher` class is responsible for monitoring local Python source files and pages to trigger app reruns [lib/streamlit/watcher/local_sources_watcher.py:52-59](). It tracks:
- The main script directory.
- Imported Python modules.
- Configured watch folders (`server.folderWatchList`).
- Streamlit app pages.

When a change is detected, it triggers callbacks registered via `register_file_change_callback` [lib/streamlit/watcher/local_sources_watcher.py:124-126](). For Python modules, it attempts to evict changed modules from `sys.modules` to ensure they are reloaded on the next execution [lib/streamlit/watcher/local_sources_watcher.py:155-170]().

**`LocalSourcesWatcher` Workflow**
```mermaid
graph TD
    A[Streamlit App Start] --> B{LocalSourcesWatcher.init()};
    B --> C[Register main script path];
    B --> D[Register configured watch folders];
    B --> E[Register app pages];
    C & D & E --> F[PathWatcher.watch_file/watch_dir];
    F --> G{File/Directory Change Detected};
    G -- "on_path_changed(filepath)" --> H[LocalSourcesWatcher.on_path_changed()];
    H --> I[Evict changed modules from sys.modules];
    H --> J[Invoke registered callbacks];
    J --> K[Trigger App Rerun];
```
Sources: [lib/streamlit/watcher/local_sources_watcher.py:61-81](), [lib/streamlit/watcher/local_sources_watcher.py:82-123](), [lib/streamlit/watcher/local_sources_watcher.py:127-170]()

### `path_watcher.py`

This module acts as an abstraction layer for different file watching implementations. It determines which concrete `PathWatcher` class to use based on configuration and system capabilities [lib/streamlit/watcher/path_watcher.py:135-148]().

- **`get_default_path_watcher_class()`**: Returns the appropriate watcher class (`EventBasedPathWatcher`, `PollingPathWatcher`, or `NoOpPathWatcher`) [lib/streamlit/watcher/path_watcher.py:210-268]().
- **`watch_file()` / `watch_dir()`**: Public functions to register a file or directory for watching [lib/streamlit/watcher/path_watcher.py:151-185](), [lib/streamlit/watcher/path_watcher.py:188-203]().

**Path Watcher Selection Logic**
```mermaid
graph TD
    A[Start Streamlit] --> B{config.get_option("server.fileWatcherType")};
    B -- "auto" --> C{Is watchdog available?};
    C -- "Yes" --> D[EventBasedPathWatcher];
    C -- "No" --> E{Is WSL?};
    E -- "Yes" --> F[PollingPathWatcher (with warning)];
    E -- "No" --> G[PollingPathWatcher (with suggestion to install watchdog)];
    B -- "watchdog" --> H{Is watchdog available?};
    H -- "Yes" --> D;
    H -- "No" --> I[NoOpPathWatcher (with error)];
    B -- "poll" --> F;
    B -- "none" --> J[NoOpPathWatcher];
```
Sources: [lib/streamlit/watcher/path_watcher.py:135-148](), [lib/streamlit/watcher/path_watcher.py:63-71](), [lib/streamlit/watcher/path_watcher.py:81-98](), [lib/streamlit/watcher/path_watcher.py:38-46]()

### `event_based_path_watcher.py`

This watcher uses the `watchdog` library to listen for file system events [lib/streamlit/watcher/event_based_path_watcher.py:15-16](). It is generally more performant than polling.

- **`EventBasedPathWatcher`**: Watches a single file or directory. For files, it compares content hashes to detect changes. For directories, it detects any file activity within the directory [lib/streamlit/watcher/event_based_path_watcher.py:94-108]().
- **`_MultiPathWatcher`**: A singleton that manages multiple `EventBasedPathWatcher` instances and their underlying `watchdog.observer.Observer` [lib/streamlit/watcher/event_based_path_watcher.py:168-178]().
- **Windows-specific considerations**: Includes logic to mitigate spurious events from Windows Defender, Search Indexer, etc., by checking modification times and content hashes [lib/streamlit/watcher/event_based_path_watcher.py:36-52]().
Sources: [lib/streamlit/watcher/event_based_path_watcher.py:15-52](), [lib/streamlit/watcher/event_based_path_watcher.py:94-108](), [lib/streamlit/watcher/event_based_path_watcher.py:168-178]()

### `polling_path_watcher.py`

This watcher periodically checks files for changes by comparing their modification times and content hashes [lib/streamlit/watcher/polling_path_watcher.py:38-39](). It is used as a fallback when `watchdog` is not available or explicitly configured.

- **`PollingPathWatcher`**: Uses a `ThreadPoolExecutor` to schedule periodic checks for changes [lib/streamlit/watcher/polling_path_watcher.py:41-42](), [lib/streamlit/watcher/polling_path_watcher.py:88-93]().
- **Change Detection**: Compares `path_modification_time` and `calc_hash_with_blocking_retries` to determine if a file has changed [lib/streamlit/watcher/polling_path_watcher.py:100-117]().
Sources: [lib/streamlit/watcher/polling_path_watcher.py:38-39](), [lib/streamlit/watcher/polling_path_watcher.py:41-42](), [lib/streamlit/watcher/polling_path_watcher.py:88-93](), [lib/streamlit/watcher/polling_path_watcher.py:100-117]()

### `util.py`

This module provides common utilities for path watchers, including:
- **`_normalize_path_for_comparison()`**: Normalizes paths for consistent comparison across different operating systems, especially Windows [lib/streamlit/watcher/util.py:46-70]().
- **`paths_are_same()`**: Checks if two paths refer to the same canonical location [lib/streamlit/watcher/util.py:73-77]().
- **`path_is_in_directory()`**: Determines if a path is within a given directory [lib/streamlit/watcher/util.py:80-94]().
- **`calc_hash_with_blocking_retries()`**: Calculates the content hash of a file or directory, with retries to handle race conditions during file writes [lib/streamlit/watcher/util.py:96-135]().
- **`path_modification_time()`**: Returns the modification time of a path, also with retries [lib/streamlit/watcher/util.py:138-170]().
Sources: [lib/streamlit/watcher/util.py:46-70](), [lib/streamlit/watcher/util.py:73-77](), [lib/streamlit/watcher/util.py:80-94](), [lib/streamlit/watcher/util.py:96-135](), [lib/streamlit/watcher/util.py:138-170]()

## Implementation Details

### Data Flow for Secrets Reloading
Streamlit uses a signal-based approach to handle secrets updates. When the `path_watcher` detects a file change, it triggers a reset across the system.

| Function/Method | Role |
| :--- | :--- |
| `_load()` | Iterates through potential secret file paths and environment variables to populate the internal cache [lib/streamlit/runtime/secrets.py:410-440](). |
| `_reset()` | Clears the internal cache and notifies listeners via the `file_change_listener` signal [lib/streamlit/runtime/secrets.py:330-340](). |
| `BaseConnection._on_secrets_changed` | A listener that automatically resets the underlying raw connection object (e.g., SQLAlchemy Engine) when its specific secret section changes [lib/streamlit/connections/base_connection.py:97-110](). |

### Error Handling
The `_MISSING_ENTRY_HINT` constant provides user-friendly messages for missing secrets [lib/streamlit/runtime/secrets.py:94-98]().

If a secret is missing, the system raises a `StreamlitSecretNotFoundError` [lib/streamlit/runtime/secrets.py:31]().

Sources: [lib/streamlit/runtime/secrets.py:94-98](), [lib/streamlit/runtime/secrets.py:31](), [lib/streamlit/runtime/secrets.py:330-340](), [lib/streamlit/connections/base_connection.py:97-110]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/__snapshots__/linux/st_dataframe_column_types_test/st_dataframe-interval_types[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_dataframe_column_types_test/st_dataframe-interval_types[dark_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-area_chart_column[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-area_chart_column[dark_theme-chromium].png)
- [e2e_playwright/basic_app.py](e2e_playwright/basic_app.py)
- [e2e_playwright/basic_app_test.py](e2e_playwright/basic_app_test.py)
- [e2e_playwright/config_static_serving.py](e2e_playwright/config_static_serving.py)
- [e2e_playwright/config_static_serving_test.py](e2e_playwright/config_static_serving_test.py)
- [e2e_playwright/conftest.py](e2e_playwright/conftest.py)
- [e2e_playwright/forward_msg_cache.py](e2e_playwright/forward_msg_cache.py)
- [e2e_playwright/forward_msg_cache_test.py](e2e_playwright/forward_msg_cache_test.py)
- [e2e_playwright/load_testing/test_load.py](e2e_playwright/load_testing/test_load.py)
- [e2e_playwright/multipage_apps/mpa_v2_custom_theme_test.py](e2e_playwright/multipage_apps/mpa_v2_custom_theme_test.py)
- [e2e_playwright/pytest.ini](e2e_playwright/pytest.ini)
- [e2e_playwright/shared/git_utils.py](e2e_playwright/shared/git_utils.py)
- [e2e_playwright/shared/performance.py](e2e_playwright/shared/performance.py)
- [e2e_playwright/st_query_params.py](e2e_playwright/st_query_params.py)
- [e2e_playwright/st_query_params_test.py](e2e_playwright/st_query_params_test.py)
- [e2e_playwright/web_server.py](e2e_playwright/web_server.py)
- [e2e_playwright/web_server_test.py](e2e_playwright/web_server_test.py)
- [e2e_playwright/websocket_reconnects.py](e2e_playwright/websocket_reconnects.py)
- [e2e_playwright/websocket_reconnects_test.py](e2e_playwright/websocket_reconnects_test.py)
- [lib/streamlit/runtime/__init__.py](lib/streamlit/runtime/__init__.py)
- [lib/streamlit/runtime/caching/storage/__init__.py](lib/streamlit/runtime/caching/storage/__init__.py)
- [lib/streamlit/runtime/state/query_params.py](lib/streamlit/runtime/state/query_params.py)
- [lib/streamlit/runtime/state/query_params_proxy.py](lib/streamlit/runtime/state/query_params_proxy.py)
- [lib/streamlit/testing/v1/__init__.py](lib/streamlit/testing/v1/__init__.py)
- [lib/streamlit/testing/v1/app_test.py](lib/streamlit/testing/v1/app_test.py)
- [lib/streamlit/testing/v1/element_tree.py](lib/streamlit/testing/v1/element_tree.py)
- [lib/streamlit/testing/v1/errors.py](lib/streamlit/testing/v1/errors.py)
- [lib/streamlit/testing/v1/local_script_runner.py](lib/streamlit/testing/v1/local_script_runner.py)
- [lib/tests/conftest.py](lib/tests/conftest.py)
- [lib/tests/streamlit/runtime/scriptrunner/test_data/asyncio_event_loop.py](lib/tests/streamlit/runtime/scriptrunner/test_data/asyncio_event_loop.py)
- [lib/tests/streamlit/runtime/state/query_params_proxy_test.py](lib/tests/streamlit/runtime/state/query_params_proxy_test.py)
- [lib/tests/streamlit/runtime/state/query_params_test.py](lib/tests/streamlit/runtime/state/query_params_test.py)
- [lib/tests/streamlit/testing/app_test_test.py](lib/tests/streamlit/testing/app_test_test.py)
- [lib/tests/streamlit/testing/element_tree_test.py](lib/tests/streamlit/testing/element_tree_test.py)

</details>



Streamlit utilizes a multi-layered testing strategy to ensure the stability of the library across different environments and use cases. This strategy spans from low-level unit tests for internal logic to high-level end-to-end (E2E) tests that verify the entire stack, including the frontend UI and WebSocket communication.

## Testing Layers Overview

The testing infrastructure is divided into three primary categories:

1.  **Python Unit Tests**: Located in `lib/tests/`, these test individual Python modules, classes, and functions in isolation.
2.  **AppTest Framework**: A specialized Python testing layer that simulates a running Streamlit app without a browser. It allows for programmatic interaction with widgets and inspection of the rendered element tree.
3.  **Playwright E2E Tests**: Located in `e2e_playwright/`, these tests drive a real browser to verify the full integration of the Python backend, Tornado/Starlette server, and React frontend.

### Testing Strategy Comparison

| Layer | Tool | Scope | Speed | Use Case |
| :--- | :--- | :--- | :--- | :--- |
| **Unit** | `pytest` | Internal logic, utility functions | Fast | Validating algorithms, state transitions. |
| **AppTest** | `testing/v1` | App logic, widget interactions | Medium | Verifying script execution flow and element output. |
| **E2E** | `Playwright` | Full stack, Visual regressions | Slow | Verifying UI appearance and browser behavior. |

Sources: `e2e_playwright/AGENTS.md:1-12`()

## Python Unit Testing & AppTest

The `AppTest` framework provides a way to write "integration-lite" tests for Streamlit apps. It uses `LocalScriptRunner` to execute scripts and captures the resulting `ForwardMsg` stream to build an `ElementTree`.

For details, see [Python Unit Testing & AppTest](#18.1).

### Key Components
- **`AppTest`**: The entry point for simulating an app. It can be initialized from a file, string, or function [lib/streamlit/testing/v1/app_test.py:205-211]().
- **`LocalScriptRunner`**: A specialized `ScriptRunner` that bypasses the network layer to execute scripts in the same process [lib/streamlit/testing/v1/local_script_runner.py:40-50](). It also manages its own `asyncio` event loop, ensuring isolation between test runs [lib/streamlit/testing/v1/local_script_runner.py:62-63]().
- **`ElementTree`**: A queryable representation of the app's UI elements, allowing assertions like `at.button[0].label == "Submit"` [lib/streamlit/testing/v1/element_tree.py:157-161]().

### AppTest Execution Flow
The following diagram shows how `AppTest` bridges the gap between a Python script and a queryable UI tree.

**AppTest Simulation Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserScript["'User App Script'"]
        TestLogic["'Test Assertions'"]
    end

    subgraph "Code Entity Space"
        AppTest["AppTest (lib/streamlit/testing/v1/app_test.py)"]
        LSR["LocalScriptRunner (lib/streamlit/testing/v1/local_script_runner.py)"]
        ET["ElementTree (lib/streamlit/testing/v1/element_tree.py)"]
        FMsg["ForwardMsg (lib/streamlit/proto/ForwardMsg_pb2.py)"]
    end

    UserScript --> AppTest
    AppTest -->|run()| LSR
    LSR -->|emits ForwardMsg| FMsg
    FMsg -->|parse_tree_from_messages()| ET
    ET --> TestLogic
```
Sources: `lib/streamlit/testing/v1/app_test.py:195-214`(), `lib/streamlit/testing/v1/local_script_runner.py:40-171`(), `lib/streamlit/testing/v1/element_tree.py:29-42`()

## End-to-End Testing with Playwright

E2E tests verify the complete Streamlit system from a user's perspective. These tests are essential for verifying visual appearance, complex frontend interactions (like drag-and-drop), and network-related features.

For details, see [End-to-End Testing with Playwright](#18.2).

### Infrastructure Components
- **Fixtures**: `e2e_playwright/conftest.py` provides global fixtures like `app` (a Playwright `Page`) and `themed_app` for testing across light and dark modes [e2e_playwright/conftest.py:16-1862]().
- **Snapshots**: Uses `expect(locator).to_have_screenshot()` to perform pixel-perfect visual regression testing [e2e_playwright/conftest.py:53]().
- **External Mode**: Infrastructure to run tests against externally hosted apps (e.g., in Snowflake) using `AppTarget` to abstract away iframe complexities [e2e_playwright/conftest.py:83-114]().

### E2E Test Execution Model
The diagram below illustrates how Playwright interacts with the running Streamlit server and the browser.

**E2E Playwright Integration**
```mermaid
graph LR
    subgraph "Test Process"
        Pytest["pytest"]
        Conftest["e2e_playwright/conftest.py (fixtures)"]
        AppTarget["e2e_playwright/shared/app_target.py (AppTarget)"]
    end

    subgraph "Application"
        StreamlitServer["Streamlit Server (Tornado/Starlette)"]
        Browser["Browser (Chromium/Firefox/Webkit)"]
    end

    Pytest --> Conftest
    Conftest -->|starts| StreamlitServer
    Conftest -->|launches| Browser
    Browser -->|WebSocket| StreamlitServer
    AppTarget -->|interacts with| Browser
```
Sources: `e2e_playwright/conftest.py:39-114`(), `e2e_playwright/shared/app_target.py:1-59`()

## Performance and Trace Capture

Streamlit's testing infrastructure includes specialized utilities for performance profiling. This is primarily handled via the Chrome DevTools Protocol (CDP) to capture traces, long tasks, and network metrics during E2E runs.

- **`measure_performance`**: A context manager that enables performance and network tracking via CDP [e2e_playwright/shared/performance.py:105-127]().
- **`CAPTURE_TRACES_SCRIPT`**: Injected JavaScript that uses `PerformanceObserver` to monitor 'longtask', 'paint', and 'navigation' entries [e2e_playwright/shared/performance.py:35-51]().

Sources: `e2e_playwright/shared/performance.py:35-72`(), `e2e_playwright/conftest.py:61-65`()

---

# Page: Python Unit Testing & AppTest

# Python Unit Testing & AppTest

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/streamlit/runtime/__init__.py](lib/streamlit/runtime/__init__.py)
- [lib/streamlit/runtime/caching/storage/__init__.py](lib/streamlit/runtime/caching/storage/__init__.py)
- [lib/streamlit/testing/v1/__init__.py](lib/streamlit/testing/v1/__init__.py)
- [lib/streamlit/testing/v1/app_test.py](lib/streamlit/testing/v1/app_test.py)
- [lib/streamlit/testing/v1/element_tree.py](lib/streamlit/testing/v1/element_tree.py)
- [lib/streamlit/testing/v1/errors.py](lib/streamlit/testing/v1/errors.py)
- [lib/streamlit/testing/v1/local_script_runner.py](lib/streamlit/testing/v1/local_script_runner.py)
- [lib/tests/conftest.py](lib/tests/conftest.py)
- [lib/tests/streamlit/runtime/scriptrunner/test_data/asyncio_event_loop.py](lib/tests/streamlit/runtime/scriptrunner/test_data/asyncio_event_loop.py)
- [lib/tests/streamlit/testing/app_test_test.py](lib/tests/streamlit/testing/app_test_test.py)
- [lib/tests/streamlit/testing/element_tree_test.py](lib/tests/streamlit/testing/element_tree_test.py)

</details>



The Streamlit testing framework provides a high-level API for simulating app execution, inspecting rendered elements, and interacting with widgets without a browser. It bridges the gap between low-level unit tests and heavy end-to-end Playwright tests by running the Streamlit script in a specialized `LocalScriptRunner` and parsing the resulting `ForwardMsg` stream into an `ElementTree`.

## AppTest Framework

The `AppTest` class is the primary entry point for testing Streamlit apps. It manages the lifecycle of a simulated session, including Session State, query parameters, and secrets [lib/streamlit/testing/v1/app_test.py:122-194]().

### Initialization Methods
`AppTest` can be initialized from three different sources:
*   **`from_file(path)`**: Loads a script from the filesystem. This is the recommended approach for testing production apps [lib/streamlit/testing/v1/app_test.py:205-206]().
*   **`from_string(script_body)`**: Useful for small, self-contained test cases defined inline [lib/streamlit/testing/v1/app_test.py:208-209]().
*   **`from_function(func)`**: Executes a Python function as if it were a Streamlit script [lib/streamlit/testing/v1/app_test.py:211-212]().

### Execution Lifecycle
Unlike a live app, `AppTest` does not automatically rerun when values change. Developers must explicitly call `.run()` to trigger script execution [lib/streamlit/testing/v1/app_test.py:214-216]().

| Method | Description |
| :--- | :--- |
| `run()` | Executes the script and returns the updated `ElementTree` [lib/streamlit/testing/v1/app_test.py:440-454](). |
| `switch_page()` | Changes the active page in a multi-page app context [lib/streamlit/testing/v1/app_test.py:410-438](). |
| `secrets` | A dictionary-like interface to inject secrets into `st.secrets` [lib/streamlit/testing/v1/app_test.py:175-177](). |
| `session_state` | A `SafeSessionState` instance for manipulating app state [lib/streamlit/testing/v1/app_test.py:122-194](). |

**Sources:** [lib/streamlit/testing/v1/app_test.py:122-216](), [lib/streamlit/testing/v1/app_test.py:410-454]().

## LocalScriptRunner & Data Flow

`LocalScriptRunner` is a specialized subclass of `ScriptRunner` designed for synchronous execution within a test thread [lib/streamlit/testing/v1/local_script_runner.py:40]().

### Implementation Details
1.  **Event Capture**: It connects to the `on_event` signal to capture `ScriptRunnerEvent.ENQUEUE_FORWARD_MSG` events [lib/streamlit/testing/v1/local_script_runner.py:89-114]().
2.  **Message Queueing**: Intercepted messages are stored in a `ForwardMsgQueue` [lib/streamlit/testing/v1/local_script_runner.py:57]().
3.  **Parsing**: After the script reaches a terminal state (shutdown), the accumulated `ForwardMsg` list is passed to `parse_tree_from_messages` to construct the `ElementTree` [lib/streamlit/testing/v1/local_script_runner.py:154-156]().

### System Data Flow: From Script to ElementTree
This diagram traces how a script execution results in a queryable tree.

Title: AppTest Execution Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserTest["Python Test Code"]
        AppScript["Streamlit App Script"]
    end

    subgraph "Code Entity Space"
        AT["AppTest (app_test.py)"]
        LSR["LocalScriptRunner (local_script_runner.py)"]
        SR["ScriptRunner (scriptrunner.py)"]
        FMQ["ForwardMsgQueue (forward_msg_queue.py)"]
        ETP["parse_tree_from_messages (element_tree.py)"]
        ET["ElementTree (element_tree.py)"]
    end

    UserTest -- "AppTest.from_function(script).run()" --> AT
    AT -- "LSR.run(widget_state)" --> LSR
    LSR -- "SR.start()" --> SR
    SR -- "st.write() -> ForwardMsg" --> FMQ
    LSR -- "require_widgets_deltas(timeout)" --> LSR
    LSR -- "LSR.forward_msgs()" --> FMQ
    FMQ -- "List[ForwardMsg]" --> ETP
    ETP -- "Builds Tree" --> ET
    ET -- "Return to Test" --> UserTest
```
**Sources:** [lib/streamlit/testing/v1/local_script_runner.py:39-156](), [lib/streamlit/testing/v1/app_test.py:440-454]().

## ElementTree & Querying

The `ElementTree` represents the logical structure of the rendered app. It contains a hierarchy of `Node` objects, which can be either `Block` (containers like columns, tabs) or `Element` (leaf nodes like buttons, text) [lib/streamlit/testing/v1/element_tree.py:157-161]().

### Element Selection
Elements are accessed via properties on the tree or blocks. For example, `at.button` returns an `ElementList[Button]` [lib/streamlit/testing/v1/app_test.py:45-94]().

*   **Indexing**: `at.button[0]` retrieves the first button [lib/tests/streamlit/testing/element_tree_test.py:124]().
*   **Key Filtering**: `at.button(key="my_key")` retrieves a specific widget by its user-defined key [lib/tests/streamlit/testing/app_test_test.py:38]().
*   **Value Access**: Every element has a `.value` property representing its current state (e.g., the text in a `st.text` or the boolean state of a `st.button`) [lib/streamlit/testing/v1/element_tree.py:161]().

### Interaction API
Widgets provide methods to simulate user input:
*   **Button**: `.click()` [lib/tests/streamlit/testing/element_tree_test.py:127]().
*   **Checkbox**: `.check()`, `.uncheck()` [lib/tests/streamlit/testing/element_tree_test.py:205-208]().
*   **TextInput/Slider**: `.set_value(v)` [lib/tests/streamlit/testing/element_tree_test.py:181]().

### Element Hierarchy Mapping
This diagram maps the internal Python classes to the Protobuf messages they wrap.

Title: ElementTree Class Hierarchy and Proto Mapping
```mermaid
classDiagram
    class Node {
        <<abstract>>
    }
    class Element {
        +proto: ElementProto
        +value: Any
        +run() AppTest
    }
    class Block {
        +proto: BlockProto
        +children: List[Node]
    }
    class Widget {
        +set_value(v)
    }

    Node <|-- Element
    Node <|-- Block
    Element <|-- Widget
    Widget <|-- Button
    Widget <|-- TextInput
    Element <|-- Markdown
    Block <|-- Column
    Block <|-- Tab

    note for Element "Wraps streamlit.proto.Element_pb2"
    note for Block "Wraps streamlit.proto.Block_pb2"
```
**Sources:** [lib/streamlit/testing/v1/element_tree.py:157-161](), [lib/streamlit/testing/v1/app_test.py:45-94](), [lib/tests/streamlit/testing/element_tree_test.py:124](), [lib/tests/streamlit/testing/app_test_test.py:38](), [lib/tests/streamlit/testing/element_tree_test.py:127](), [lib/tests/streamlit/testing/element_tree_test.py:205-208](), [lib/tests/streamlit/testing/element_tree_test.py:181]().

## Thread Safety and Session State

Streamlit's `SafeSessionState` ensures that the `AppTest` environment mimics the thread-safe behavior of the real `Runtime`.

### SafeSessionState Proxy
The `SafeSessionState` class wraps the underlying `SessionState` and uses a `threading.RLock` to prevent race conditions during script execution [lib/streamlit/runtime/state/safe_session_state.py:31-52](). In a testing context, this allows the test thread to safely inspect or modify state while the `LocalScriptRunner` thread might be accessing it.

### Testing Key
The `TESTING_KEY` is injected into the session state during `AppTest` initialization to signal that the app is running in a test environment [lib/streamlit/runtime/state/common.py:38]().

**Sources:** [lib/streamlit/runtime/state/safe_session_state.py:31-52](), [lib/streamlit/runtime/state/common.py:38]().

## Common Test Patterns

### Basic Widget Interaction
Tests typically follow the "Initialize -> Run -> Interact -> Run -> Assert" pattern.

```python
def test_widget_flow():
    at = AppTest.from_string("import streamlit as st; st.button('Click')").run()
    assert at.button[0].value == False
    at.button[0].click().run()
    assert at.button[0].value == True
```
**Sources:** [lib/tests/streamlit/testing/element_tree_test.py:116-136]()

### Testing Multi-page Navigation
`AppTest` supports switching pages via the `PagesManager` logic.

```python
def test_nav():
    at = AppTest.from_file("main.py").run()
    at.switch_page("pages/settings.py").run()
    assert at.title[0].value == "Settings"
```
**Sources:** [lib/streamlit/testing/v1/app_test.py:410-438]()

### Query Narrowing
You can query elements within a specific block to avoid ambiguity.

```python
def test_block_querying():
    at = AppTest.from_function(my_script).run()
    # Only find text inside the first expander
    text_in_expander = at.expander[0].text[0].value
```
**Sources:** [lib/streamlit/testing/v1/element_tree.py:102-108]()

### Conftest Fixtures
The `lib/tests/conftest.py` file defines global pytest fixtures that are automatically loaded for tests.
*   **Configuration Patching**: It patches `streamlit.config.open` to provide a consistent `config.toml` content for tests, ensuring `unitTest = true` and `gatherUsageStats = false` [lib/tests/conftest.py:38-44]().
*   **Integration Test Markers**: It defines a `--require-integration` CLI option and a `require_integration` marker to selectively run integration tests, especially those requiring `snowflake.snowpark` [lib/tests/conftest.py:74-99]().
*   **Benchmark Fixture**: The `benchmark` fixture adds a `pytest.mark.performance` marker to tests that use it, allowing for performance test isolation [lib/tests/conftest.py:127-167]().
*   **Anyio Backend**: Pins the `anyio` backend to `asyncio` to prevent issues with undeclared backends in minimum-dependency environments [lib/tests/conftest.py:138-144]().
*   **MPA V2 Mode**: The `enable_mpa_v2_mode` helper function allows tests to explicitly set the `PagesManager` to MPA v2 mode, which uses `st.navigation()` for page definition [lib/tests/conftest.py:169-179]().

**Sources:** [lib/tests/conftest.py:38-44](), [lib/tests/conftest.py:74-99](), [lib/tests/conftest.py:127-167](), [lib/tests/conftest.py:138-144](), [lib/tests/conftest.py:169-179]().

---

# Page: End-to-End Testing with Playwright

# End-to-End Testing with Playwright

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/__snapshots__/linux/st_dataframe_column_types_test/st_dataframe-interval_types[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_dataframe_column_types_test/st_dataframe-interval_types[dark_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-area_chart_column[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_dataframe_config_test/st_dataframe-area_chart_column[dark_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_time_input_test/st_time_input-dynamic_initial[chromium].png](e2e_playwright/__snapshots__/linux/st_time_input_test/st_time_input-dynamic_initial[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_time_input_test/st_time_input-dynamic_initial[firefox].png](e2e_playwright/__snapshots__/linux/st_time_input_test/st_time_input-dynamic_initial[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_time_input_test/st_time_input-dynamic_initial[webkit].png](e2e_playwright/__snapshots__/linux/st_time_input_test/st_time_input-dynamic_initial[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_time_input_test/st_time_input-dynamic_updated[chromium].png](e2e_playwright/__snapshots__/linux/st_time_input_test/st_time_input-dynamic_updated[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_time_input_test/st_time_input-dynamic_updated[firefox].png](e2e_playwright/__snapshots__/linux/st_time_input_test/st_time_input-dynamic_updated[firefox].png)
- [e2e_playwright/__snapshots__/linux/st_time_input_test/st_time_input-dynamic_updated[webkit].png](e2e_playwright/__snapshots__/linux/st_time_input_test/st_time_input-dynamic_updated[webkit].png)
- [e2e_playwright/basic_app.py](e2e_playwright/basic_app.py)
- [e2e_playwright/basic_app_test.py](e2e_playwright/basic_app_test.py)
- [e2e_playwright/config_static_serving.py](e2e_playwright/config_static_serving.py)
- [e2e_playwright/config_static_serving_test.py](e2e_playwright/config_static_serving_test.py)
- [e2e_playwright/conftest.py](e2e_playwright/conftest.py)
- [e2e_playwright/forward_msg_cache.py](e2e_playwright/forward_msg_cache.py)
- [e2e_playwright/forward_msg_cache_test.py](e2e_playwright/forward_msg_cache_test.py)
- [e2e_playwright/load_testing/test_load.py](e2e_playwright/load_testing/test_load.py)
- [e2e_playwright/multipage_apps/mpa_v2_custom_theme_test.py](e2e_playwright/multipage_apps/mpa_v2_custom_theme_test.py)
- [e2e_playwright/pytest.ini](e2e_playwright/pytest.ini)
- [e2e_playwright/shared/app_utils.py](e2e_playwright/shared/app_utils.py)
- [e2e_playwright/shared/git_utils.py](e2e_playwright/shared/git_utils.py)
- [e2e_playwright/shared/performance.py](e2e_playwright/shared/performance.py)
- [e2e_playwright/st_query_params.py](e2e_playwright/st_query_params.py)
- [e2e_playwright/st_query_params_test.py](e2e_playwright/st_query_params_test.py)
- [e2e_playwright/st_spinner.py](e2e_playwright/st_spinner.py)
- [e2e_playwright/st_spinner_test.py](e2e_playwright/st_spinner_test.py)
- [e2e_playwright/st_time_input.py](e2e_playwright/st_time_input.py)
- [e2e_playwright/st_time_input_test.py](e2e_playwright/st_time_input_test.py)
- [e2e_playwright/web_server.py](e2e_playwright/web_server.py)
- [e2e_playwright/web_server_test.py](e2e_playwright/web_server_test.py)
- [e2e_playwright/websocket_reconnects.py](e2e_playwright/websocket_reconnects.py)
- [e2e_playwright/websocket_reconnects_test.py](e2e_playwright/websocket_reconnects_test.py)
- [frontend/lib/src/components/elements/Spinner/Spinner.test.tsx](frontend/lib/src/components/elements/Spinner/Spinner.test.tsx)
- [frontend/lib/src/components/elements/Spinner/Spinner.tsx](frontend/lib/src/components/elements/Spinner/Spinner.tsx)
- [frontend/lib/src/components/elements/Spinner/styled-components.ts](frontend/lib/src/components/elements/Spinner/styled-components.ts)
- [frontend/lib/src/components/elements/Spinner/utils.test.ts](frontend/lib/src/components/elements/Spinner/utils.test.ts)
- [frontend/lib/src/components/elements/Spinner/utils.ts](frontend/lib/src/components/elements/Spinner/utils.ts)
- [frontend/lib/src/components/shared/Icon/DynamicIcon.test.tsx](frontend/lib/src/components/shared/Icon/DynamicIcon.test.tsx)
- [frontend/lib/src/components/shared/Icon/DynamicIcon.tsx](frontend/lib/src/components/shared/Icon/DynamicIcon.tsx)
- [frontend/lib/src/components/shared/Icon/Material/MaterialFontIcon.tsx](frontend/lib/src/components/shared/Icon/Material/MaterialFontIcon.tsx)
- [frontend/lib/src/components/shared/Icon/Material/styled-components.ts](frontend/lib/src/components/shared/Icon/Material/styled-components.ts)
- [frontend/lib/src/components/shared/Icon/styled-components.ts](frontend/lib/src/components/shared/Icon/styled-components.ts)
- [frontend/lib/src/components/widgets/TimeInput/TimeInput.test.tsx](frontend/lib/src/components/widgets/TimeInput/TimeInput.test.tsx)
- [frontend/lib/src/components/widgets/TimeInput/TimeInput.tsx](frontend/lib/src/components/widgets/TimeInput/TimeInput.tsx)
- [frontend/lib/src/render-tree/AppNode.interface.ts](frontend/lib/src/render-tree/AppNode.interface.ts)
- [frontend/lib/src/render-tree/AppRoot.test.ts](frontend/lib/src/render-tree/AppRoot.test.ts)
- [frontend/lib/src/render-tree/AppRoot.ts](frontend/lib/src/render-tree/AppRoot.ts)
- [frontend/lib/src/render-tree/BlockNode.test.ts](frontend/lib/src/render-tree/BlockNode.test.ts)
- [frontend/lib/src/render-tree/BlockNode.ts](frontend/lib/src/render-tree/BlockNode.ts)
- [frontend/lib/src/render-tree/ElementNode.test.ts](frontend/lib/src/render-tree/ElementNode.test.ts)
- [frontend/lib/src/render-tree/ElementNode.ts](frontend/lib/src/render-tree/ElementNode.ts)
- [frontend/lib/src/render-tree/TransientNode.test.ts](frontend/lib/src/render-tree/TransientNode.test.ts)
- [frontend/lib/src/render-tree/TransientNode.ts](frontend/lib/src/render-tree/TransientNode.ts)
- [frontend/lib/src/render-tree/test-utils.ts](frontend/lib/src/render-tree/test-utils.ts)
- [frontend/lib/src/render-tree/visitors/SetNodeByDeltaPathVisitor.test.ts](frontend/lib/src/render-tree/visitors/SetNodeByDeltaPathVisitor.test.ts)
- [frontend/lib/src/render-tree/visitors/SetNodeByDeltaPathVisitor.ts](frontend/lib/src/render-tree/visitors/SetNodeByDeltaPathVisitor.ts)
- [lib/streamlit/runtime/state/query_params.py](lib/streamlit/runtime/state/query_params.py)
- [lib/streamlit/runtime/state/query_params_proxy.py](lib/streamlit/runtime/state/query_params_proxy.py)
- [lib/tests/streamlit/runtime/state/query_params_proxy_test.py](lib/tests/streamlit/runtime/state/query_params_proxy_test.py)
- [lib/tests/streamlit/runtime/state/query_params_test.py](lib/tests/streamlit/runtime/state/query_params_test.py)
- [lib/tests/streamlit/typing/time_input_types.py](lib/tests/streamlit/typing/time_input_types.py)
- [proto/streamlit/proto/Spinner.proto](proto/streamlit/proto/Spinner.proto)
- [proto/streamlit/proto/TimeInput.proto](proto/streamlit/proto/TimeInput.proto)

</details>



End-to-end (E2E) tests in Streamlit verify the complete system—including the Python backend, WebSocket communication via Protocol Buffers, and React frontend rendering—from a user's perspective [e2e_playwright/AGENTS.md:3-3](). These tests serve as black-box verification to complement unit tests by ensuring that features work correctly across the entire stack and appear correctly to the eye [e2e_playwright/AGENTS.md:3-3]().

## Test Structure and Location

E2E tests are located in the `e2e_playwright/` directory [e2e_playwright/AGENTS.md:7-7](). Each logical test scenario typically consists of two files:

1.  **App Script (`*.py`)**: A standard Streamlit application script that exercises specific features or widgets [e2e_playwright/AGENTS.md:9-9]().
2.  **Test File (`*_test.py`)**: A Playwright-based pytest file that launches the app script, interacts with the DOM, and asserts behavior [e2e_playwright/AGENTS.md:10-10]().

If a test is specific to a Streamlit element, the filename is prefixed with `st_<element_name>` (e.g., `st_markdown.py` and `st_markdown_test.py`) [e2e_playwright/AGENTS.md:11-11]().

### Natural Language to Code Entity Space: Test Artifacts

The following diagram maps high-level testing concepts to specific file entities and directory structures used in the E2E suite.

| Concept | Code Entity / Path |
| :--- | :--- |
| **Test Logic** | `e2e_playwright/*_test.py` |
| **Subject App** | `e2e_playwright/*.py` |
| **Visual Baselines** | `e2e_playwright/__snapshots__/<os>/` |
| **Failure Logs** | `e2e_playwright/test-results/` |
| **Common Helpers** | `e2e_playwright/shared/app_utils.py` |

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Visual Verification"]
        B["Test Orchestration"]
        C["Streamlit App State"]
    end

    subgraph "Code Entity Space"
        A --> SN["__snapshots__/ (Directory)"]
        A --> AS["assert_snapshot (Fixture)"]
        B --> CF["conftest.py (Global Fixtures)"]
        B --> PT["pytest (Test Runner)"]
        C["Streamlit App State"] --> ASL["wait_for_app_loaded (Function)"]
        C --> WAR["wait_for_app_run (Function)"]
    end

    style CF stroke-dasharray: 5 5
```
Sources: [e2e_playwright/AGENTS.md:13-25](), [e2e_playwright/conftest.py:15-18]()

## Core Fixtures and conftest.py

The `e2e_playwright/conftest.py` file defines the global infrastructure for E2E testing. It manages browser lifecycles, app server startup, and provides several key fixtures [e2e_playwright/conftest.py:15-18]().

### Key Fixtures
*   `app`: A Playwright `Page` fixture configured for the light theme [e2e_playwright/AGENTS.md:23-23]().
*   `themed_app`: Runs the test against both light and dark themes [e2e_playwright/AGENTS.md:24-24]().
*   `app_target`: An abstraction (`AppTarget`) that provides a stable way to interact with the app DOM, regardless of whether it is running locally or inside an iframe [e2e_playwright/conftest.py:56-59](), [e2e_playwright/AGENTS.md:25-25]().
*   `assert_snapshot`: A fixture for performing pixel-diffing against baseline images [e2e_playwright/AGENTS.md:28-28]().

### App Execution Control
Streamlit scripts are asynchronous and reactive. Helpers in `conftest.py` ensure the test waits for the backend to finish processing before making assertions:
*   `wait_for_app_loaded(app)`: Blocks until the initial connection and first script run complete [e2e_playwright/AGENTS.md:30-30]().
*   `wait_for_app_run(app)`: Blocks until a subsequent rerun (triggered by a widget) finishes [e2e_playwright/AGENTS.md:29-29]().

Sources: [e2e_playwright/conftest.py:42-53](), [e2e_playwright/AGENTS.md:21-32]()

## Snapshot Testing

Snapshot testing is used to detect visual regressions. Screenshots are stored in OS-specific directories under `e2e_playwright/__snapshots__/` to account for font rendering differences across Linux, macOS, and Windows [e2e_playwright/AGENTS.md:19-21]().

When a snapshot test fails, the diffs are stored in `e2e_playwright/test-results/snapshot-tests-failures/` [e2e_playwright/AGENTS.md:24-24](). Developers can update snapshots by running pytest with the `--snapshot-update` flag.

### Implementation Example: st.markdown
In `st_markdown_test.py`, the `themed_app` and `assert_snapshot` fixtures are used to verify that complex markdown renders correctly in both themes [e2e_playwright/st_markdown_test.py:33-35]().

```python
def test_different_markdown_elements_in_one_block_displayed(
    themed_app: Page, assert_snapshot: ImageCompareFunction
):
    mixed_markdown_element = (
        get_element_by_key(themed_app, "mixed_markdown")
        .get_by_test_id("stMarkdown")
        .first
    )
    expect(mixed_markdown_element).to_be_visible()
    assert_snapshot(mixed_markdown_element, name="st_markdown-many_elements_in_one_block")
```
Sources: [e2e_playwright/st_markdown_test.py:33-53](), [e2e_playwright/AGENTS.md:12-17]()

## app_utils Helpers

The `e2e_playwright/shared/app_utils.py` module contains high-level abstractions for interacting with Streamlit widgets. These helpers prioritize stable locators over fragile CSS selectors [e2e_playwright/shared/app_utils.py:1-22]().

### Recommended Locator Strategy
1.  **By Label**: Use helpers like `get_text_input(page, "My Label")` [e2e_playwright/shared/app_utils.py:167-167]().
2.  **By Key**: If an element lacks a label but has a `key`, use `get_element_by_key` [e2e_playwright/AGENTS.md:79-80]().
3.  **By Test ID**: Use `get_by_test_id("stMarkdown")` for internal Streamlit components [e2e_playwright/AGENTS.md:89-89]().

### Common Helper Functions
| Function | Purpose |
| :--- | :--- |
| `get_text_input` | Finds an `st.text_input` by its label [e2e_playwright/shared/app_utils.py:167](). |
| `select_selectbox_option` | Clicks a selectbox and chooses an option by text [e2e_playwright/shared/app_utils.py:230](). |
| `get_chat_input` | Locates the chat input container [e2e_playwright/shared/app_utils.py:60](). |
| `expect_help_tooltip` | Verifies that a help tooltip appears on hover [e2e_playwright/st_markdown_test.py:24]().
| `type_time` | Types a time into a `st.time_input` widget's spinbutton segments [e2e_playwright/shared/app_utils.py:102-109](). This function uses `press_sequentially` to simulate real keystrokes, exercising the React Aria digit buffering logic [e2e_playwright/shared/app_utils.py:112-115]().
| `get_time_input` | Retrieves a `st.time_input` widget by its label [e2e_playwright/shared/app_utils.py:80-81]().

Sources: [e2e_playwright/shared/app_utils.py:60-234](), [e2e_playwright/AGENTS.md:77-90](), [e2e_playwright/shared/app_utils.py:102-109](), [e2e_playwright/shared/app_utils.py:112-115](), [e2e_playwright/shared/app_utils.py:80-81]()

## Performance Testing

The suite includes infrastructure to measure frontend performance using the Chrome DevTools Protocol (CDP) [e2e_playwright/shared/performance.py:105-107]().

### Implementation: performance.py
The `measure_performance` context manager captures metrics such as:
*   **Network Bytes**: Compressed and uncompressed data transfer [e2e_playwright/shared/performance.py:129-130]().
*   **WebSocket Traffic**: Size and count of messages sent/received via the Streamlit protocol [e2e_playwright/shared/performance.py:143-146]().
*   **Traces**: Long tasks, paint events, and navigation timing via `PerformanceObserver` [e2e_playwright/shared/performance.py:35-51]().

```mermaid
sequenceDiagram
    participant T as Test Function
    participant P as measure_performance
    participant C as CDP Session
    participant B as Browser (Chromium)

    T->>P: enter context
    P->>C: Performance.enable
    P->>C: Network.enable
    T->>B: User Interaction
    B->>C: Network.dataReceived
    T->>P: exit context
    P->>P: Calculate execution_time
    P->>P: Report metrics
```
Sources: [e2e_playwright/shared/performance.py:81-185]()

## External App Testing

Streamlit supports running E2E tests against externally hosted apps (e.g., on Snowflake or Streamlit Community Cloud) using the `--external-app-url` flag [e2e_playwright/conftest.py:91-95]().

### Configuration Options
*   `--external-host-url`: Used when the app is embedded in an iframe within a host page (e.g., Snowsight) [e2e_playwright/conftest.py:97-104]().
*   `--external-iframe-selector`: The CSS selector for the iframe containing the app [e2e_playwright/conftest.py:106-113]().

Tests intended for this mode must be marked with `@pytest.mark.external_test` and use the `app_target` fixture instead of a bare `Page` to handle iframe switching automatically [e2e_playwright/AGENTS.md:42-49]().

Sources: [e2e_playwright/conftest.py:80-113](), [e2e_playwright/AGENTS.md:34-54]()

---

# Page: Frontend Unit Testing

# Frontend Unit Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/__snapshots__/linux/st_metric_test/st_metric-code_in_help[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_metric_test/st_metric-code_in_help[dark_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_metric_test/st_metric-code_in_help[dark_theme-firefox].png](e2e_playwright/__snapshots__/linux/st_metric_test/st_metric-code_in_help[dark_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/st_metric_test/st_metric-code_in_help[dark_theme-webkit].png](e2e_playwright/__snapshots__/linux/st_metric_test/st_metric-code_in_help[dark_theme-webkit].png)
- [e2e_playwright/__snapshots__/linux/st_metric_test/st_metric-code_in_help[light_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_metric_test/st_metric-code_in_help[light_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_metric_test/st_metric-code_in_help[light_theme-firefox].png](e2e_playwright/__snapshots__/linux/st_metric_test/st_metric-code_in_help[light_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/st_metric_test/st_metric-code_in_help[light_theme-webkit].png](e2e_playwright/__snapshots__/linux/st_metric_test/st_metric-code_in_help[light_theme-webkit].png)
- [e2e_playwright/help_tooltip.py](e2e_playwright/help_tooltip.py)
- [e2e_playwright/help_tooltip_test.py](e2e_playwright/help_tooltip_test.py)
- [e2e_playwright/st_chat_input_file_uploader_regression.py](e2e_playwright/st_chat_input_file_uploader_regression.py)
- [e2e_playwright/st_chat_input_file_uploader_regression_test.py](e2e_playwright/st_chat_input_file_uploader_regression_test.py)
- [frontend/.oxlintrc.json](frontend/.oxlintrc.json)
- [frontend/app/src/MetricsManager.test.ts](frontend/app/src/MetricsManager.test.ts)
- [frontend/app/src/MetricsManager.ts](frontend/app/src/MetricsManager.ts)
- [frontend/app/src/StreamlitLib.test.tsx](frontend/app/src/StreamlitLib.test.tsx)
- [frontend/app/src/components/StatusWidget/StatusWidget.test.tsx](frontend/app/src/components/StatusWidget/StatusWidget.test.tsx)
- [frontend/app/src/components/StatusWidget/StatusWidget.tsx](frontend/app/src/components/StatusWidget/StatusWidget.tsx)
- [frontend/app/src/components/StatusWidget/getConnectionStateUI.test.ts](frontend/app/src/components/StatusWidget/getConnectionStateUI.test.ts)
- [frontend/app/src/components/StatusWidget/getConnectionStateUI.ts](frontend/app/src/components/StatusWidget/getConnectionStateUI.ts)
- [frontend/connection/src/DefaultStreamlitEndpoints.test.ts](frontend/connection/src/DefaultStreamlitEndpoints.test.ts)
- [frontend/connection/src/DefaultStreamlitEndpoints.ts](frontend/connection/src/DefaultStreamlitEndpoints.ts)
- [frontend/connection/src/testUtils.ts](frontend/connection/src/testUtils.ts)
- [frontend/eslint.config.mjs](frontend/eslint.config.mjs)
- [frontend/lib/src/FileUploadClient.ts](frontend/lib/src/FileUploadClient.ts)
- [frontend/lib/src/SessionInfo.test.ts](frontend/lib/src/SessionInfo.test.ts)
- [frontend/lib/src/SessionInfo.ts](frontend/lib/src/SessionInfo.ts)
- [frontend/lib/src/StreamlitEndpoints.ts](frontend/lib/src/StreamlitEndpoints.ts)
- [frontend/lib/src/components/core/Maybe/Maybe.test.tsx](frontend/lib/src/components/core/Maybe/Maybe.test.tsx)
- [frontend/lib/src/components/core/Maybe/Maybe.tsx](frontend/lib/src/components/core/Maybe/Maybe.tsx)
- [frontend/lib/src/components/shared/Tooltip/Tooltip.test.tsx](frontend/lib/src/components/shared/Tooltip/Tooltip.test.tsx)
- [frontend/lib/src/components/shared/Tooltip/Tooltip.tsx](frontend/lib/src/components/shared/Tooltip/Tooltip.tsx)
- [frontend/lib/src/components/shared/Tooltip/styled-components.tsx](frontend/lib/src/components/shared/Tooltip/styled-components.tsx)
- [frontend/lib/src/components/shared/TooltipIcon/TooltipIcon.test.tsx](frontend/lib/src/components/shared/TooltipIcon/TooltipIcon.test.tsx)
- [frontend/lib/src/components/shared/UploadedFile/UploadFileInfo.ts](frontend/lib/src/components/shared/UploadedFile/UploadFileInfo.ts)
- [frontend/lib/src/components/widgets/BidiComponent/utils/idBuilder.test.tsx](frontend/lib/src/components/widgets/BidiComponent/utils/idBuilder.test.tsx)
- [frontend/lib/src/components/widgets/CameraInput/CameraInput.test.tsx](frontend/lib/src/components/widgets/CameraInput/CameraInput.test.tsx)
- [frontend/lib/src/components/widgets/CameraInput/CameraInput.tsx](frontend/lib/src/components/widgets/CameraInput/CameraInput.tsx)
- [frontend/lib/src/components/widgets/CameraInput/WebcamComponent.test.tsx](frontend/lib/src/components/widgets/CameraInput/WebcamComponent.test.tsx)
- [frontend/lib/src/components/widgets/CameraInput/WebcamComponent.tsx](frontend/lib/src/components/widgets/CameraInput/WebcamComponent.tsx)
- [frontend/lib/src/components/widgets/ChatInput/fileUpload/createFileUploadHandler.ts](frontend/lib/src/components/widgets/ChatInput/fileUpload/createFileUploadHandler.ts)
- [frontend/lib/src/components/widgets/DataFrame/menus/ButtonActionMenu.tsx](frontend/lib/src/components/widgets/DataFrame/menus/ButtonActionMenu.tsx)
- [frontend/lib/src/components/widgets/DataFrame/menus/ColumnMenu.test.tsx](frontend/lib/src/components/widgets/DataFrame/menus/ColumnMenu.test.tsx)
- [frontend/lib/src/components/widgets/DataFrame/menus/ColumnMenu.tsx](frontend/lib/src/components/widgets/DataFrame/menus/ColumnMenu.tsx)
- [frontend/lib/src/components/widgets/DataFrame/menus/FormattingMenu.test.tsx](frontend/lib/src/components/widgets/DataFrame/menus/FormattingMenu.test.tsx)
- [frontend/lib/src/components/widgets/DataFrame/menus/FormattingMenu.tsx](frontend/lib/src/components/widgets/DataFrame/menus/FormattingMenu.tsx)
- [frontend/lib/src/components/widgets/DataFrame/menus/StatisticsMenu.test.tsx](frontend/lib/src/components/widgets/DataFrame/menus/StatisticsMenu.test.tsx)
- [frontend/lib/src/components/widgets/DataFrame/menus/StatisticsMenu.tsx](frontend/lib/src/components/widgets/DataFrame/menus/StatisticsMenu.tsx)
- [frontend/lib/src/components/widgets/DataFrame/menus/styled-components.ts](frontend/lib/src/components/widgets/DataFrame/menus/styled-components.ts)
- [frontend/lib/src/hooks/useHoverSubmenu.ts](frontend/lib/src/hooks/useHoverSubmenu.ts)
- [frontend/lib/src/hooks/useScrollAnimation.ts](frontend/lib/src/hooks/useScrollAnimation.ts)
- [frontend/lib/src/hooks/useScrollToBottom.ts](frontend/lib/src/hooks/useScrollToBottom.ts)
- [frontend/lib/src/hooks/useStateRef.ts](frontend/lib/src/hooks/useStateRef.ts)
- [frontend/lib/src/mocks/mocks.ts](frontend/lib/src/mocks/mocks.ts)
- [frontend/lib/src/util/formatNumber.test.ts](frontend/lib/src/util/formatNumber.test.ts)
- [frontend/lib/src/vendor/sprintf.js/sprintfjs.test.ts](frontend/lib/src/vendor/sprintf.js/sprintfjs.test.ts)
- [frontend/utils/src/types/index.ts](frontend/utils/src/types/index.ts)
- [proto/streamlit/proto/MetricsEvent.proto](proto/streamlit/proto/MetricsEvent.proto)
- [proto/streamlit/proto/PageProfile.proto](proto/streamlit/proto/PageProfile.proto)

</details>



This page details the frontend unit testing strategy within the Streamlit codebase, focusing on Vitest setup, React Testing Library patterns, mocking techniques, and coverage tooling. It covers how tests are structured, common utilities, and examples from the `StreamlitLib` and `app` packages.

## Vitest Setup

Vitest is used as the test runner for frontend unit tests. The configuration for Vitest is typically handled at the project root, with specific configurations for different packages or test types.

The ESLint configuration [frontend/eslint.config.mjs]() includes plugins for Vitest, such as `@vitest/eslint-plugin` [frontend/eslint.config.mjs:29](), to enforce best practices and catch common errors in test files. For example, it disables rules like `vitest/expect-expect` and `vitest/no-conditional-expect` where they might be too restrictive, while enabling `vitest/no-commented-out-tests` and `vitest/no-focused-tests` to maintain clean test suites [frontend/.oxlintrc.json:96-110]().

The `.oxlintrc.json` configuration also includes the `vitest` plugin [frontend/.oxlintrc.json:9](), with specific rules configured for Vitest tests.

## React Testing Library Patterns

React Testing Library (RTL) is the primary library for testing React components. It encourages testing components in a way that resembles how users interact with them, focusing on accessibility and user experience rather than internal implementation details.

Common patterns include:
*   **Rendering components**: The `render` function from `@streamlit/lib/testing` [frontend/app/src/StreamlitLib.test.tsx:38]() is used to render React components into a virtual DOM.
*   **Interacting with components**: `userEvent` from `@testing-library/user-event` [frontend/app/src/components/StatusWidget/StatusWidget.test.tsx:18]() is used to simulate user interactions like clicks, typing, and key presses.
*   **Querying elements**: `screen` and various query methods (e.g., `getByText`, `getByRole`, `findByRole`, `queryByTestId`) from `@testing-library/react` [frontend/app/src/StreamlitLib.test.tsx:19]() are used to find elements in the rendered output.
*   **Assertions**: `expect` combined with `jest-dom` matchers (e.g., `toBeInTheDocument`, `toHaveTextContent`, `toBeVisible`) are used to assert the state and behavior of components.
*   **Asynchronous operations**: `waitFor` [frontend/app/src/StreamlitLib.test.tsx:19]() is used to wait for asynchronous updates to the DOM, such as those triggered by API calls or state changes.

### Example: `StatusWidget` Testing

The `StatusWidget.test.tsx` file [frontend/app/src/components/StatusWidget/StatusWidget.test.tsx]() demonstrates these patterns.

**Rendering and basic assertions**:
The `StatusWidget` is rendered, and its presence in the document is asserted using `getByTestId` [frontend/app/src/components/StatusWidget/StatusWidget.test.tsx:44-45]().

```typescript
render(<StatusWidget {...getProps({ showScriptChangedActions: true })} />)
expect(screen.getByTestId("stStatusWidget")).toBeInTheDocument()
```
Sources:
* [frontend/app/src/components/StatusWidget/StatusWidget.test.tsx:44-45]()

**Interacting with buttons and asserting callbacks**:
User clicks are simulated using `userEvent.click`, and `vi.fn()` mocks are used to check if callback functions are invoked correctly [frontend/app/src/components/StatusWidget/StatusWidget.test.tsx:109-111]().

```typescript
await user.click(stopButton)
expect(stopScript).toHaveBeenCalled()
```
Sources:
* [frontend/app/src/components/StatusWidget/StatusWidget.test.tsx:109-111]()

**Asynchronous updates and `waitFor`**:
When the `StatusWidget` displays a running animation, `vi.useFakeTimers()` and `vi.runAllTimers()` are used to advance time, and `waitFor` is used to wait for the "Stop" button to appear [frontend/app/src/components/StatusWidget/StatusWidget.test.tsx:91-108]().

```typescript
vi.useFakeTimers()
// ...
act(() => {
  vi.runAllTimers()
})
const stopButton = await screen.findByRole("button", { name: "Stop" })
```
Sources:
* [frontend/app/src/components/StatusWidget/StatusWidget.test.tsx:91-108]()

## Mocks and `test_util` Helpers

Mocking is crucial for isolating units under test and controlling their dependencies. Vitest's `vi.mock` and `vi.fn()` are extensively used.

### `vi.mock` for Module Dependencies

The `DefaultStreamlitEndpoints.test.ts` file [frontend/connection/src/DefaultStreamlitEndpoints.test.ts]() provides an example of mocking external modules.
It mocks `@streamlit/utils` to control `StreamlitConfig` [frontend/connection/src/DefaultStreamlitEndpoints.test.ts:18-24]() and `axios` to intercept HTTP requests [frontend/connection/src/DefaultStreamlitEndpoints.test.ts:36-41]().

```typescript
vi.mock("@streamlit/utils", async () => {
  const actual = await vi.importActual("@streamlit/utils")
  return {
    ...actual,
    get StreamlitConfig() {
      return globalThis.__mockStreamlitConfig
    },
  }
})

vi.mock("axios", async importOriginal => {
  const actual = await importOriginal<typeof import("axios")>()
  return {
    ...actual,
    default: actual.default,
  }
})
```
Sources:
* [frontend/connection/src/DefaultStreamlitEndpoints.test.ts:18-24]()
* [frontend/connection/src/DefaultStreamlitEndpoints.test.ts:36-41]()

### `vi.fn()` for Function Mocks

`vi.fn()` is used to create mock functions, allowing tests to track calls, arguments, and return values. For instance, in `StatusWidget.test.tsx`, `rerunScript` and `stopScript` are mocked [frontend/app/src/components/StatusWidget/StatusWidget.test.tsx:31-32]().

```typescript
rerunScript: vi.fn(),
stopScript: vi.fn(),
```
Sources:
* [frontend/app/src/components/StatusWidget/StatusWidget.test.tsx:31-32]()

### `lib/src/mocks/mocks.ts`

This file [frontend/lib/src/mocks/mocks.ts]() provides reusable mock objects for common Streamlit entities like `SessionInfo` and `StreamlitEndpoints`.

*   `mockSessionInfoProps`: Creates mock properties for `SessionInfo` [frontend/lib/src/mocks/mocks.ts:23-41]().
*   `mockSessionInfo`: Creates a `SessionInfo` instance with mocked properties [frontend/lib/src/mocks/mocks.ts:44-50]().
*   `mockEndpoints`: Returns a mock `StreamlitEndpoints` implementation, with all methods mocked using `vi.fn()` [frontend/lib/src/mocks/mocks.ts:53-83](). This is useful for components that interact with the Streamlit backend.

```typescript
export function mockEndpoints(
  overrides: Partial<StreamlitEndpoints> = {}
): StreamlitEndpoints {
  return {
    setStaticConfigUrl: vi.fn(),
    sendClientErrorToHost: vi.fn(),
    checkSourceUrlResponse: vi.fn(),
    buildComponentURL: vi.fn(),
    buildBidiComponentURL: vi.fn(),
    buildMediaURL: vi.fn(),
    buildDownloadUrl: vi.fn(),
    buildFileUploadURL: vi.fn(),
    buildAppPageURL: vi
      .fn()
      .mockImplementation(
        (
          _pageLinkBaseURL: string,
          page: AppPage.$Properties,
          pageIndex: number
        ) => {
          return `http://mock/app/page/${page.pageName}.${pageIndex}`
        }
      ),
    uploadFileUploaderFile: vi
      .fn()
      .mockRejectedValue(new Error("unimplemented mock endpoint")),
    deleteFileAtURL: vi
      .fn()
      .mockRejectedValue(new Error("unimplemented mock endpoint")),
    ...overrides,
  }
}
```
Sources:
* [frontend/lib/src/mocks/mocks.ts:53-83]()

### `lib/src/test_util.tsx`

This file (not fully provided, but referenced) likely contains custom render functions or other utilities specific to Streamlit's React component testing, similar to how `render` is imported from `@streamlit/lib/testing` [frontend/app/src/StreamlitLib.test.tsx:38]().

## `StreamlitLib` Tests

The `StreamlitLib.test.tsx` file [frontend/app/src/StreamlitLib.test.tsx]() serves as an example of how to test components that rely on the core `StreamlitLib` functionality. It sets up a minimal `StreamlitLibExample` React component that mimics the behavior of a Streamlit application.

### `StreamlitLibExample` Component

This component [frontend/app/src/StreamlitLib.test.tsx:125-190]() initializes key managers:
*   `WidgetStateManager`: Manages widget states and handles callbacks for reruns and form data changes [frontend/app/src/StreamlitLib.test.tsx:140-143]().
*   `ComponentRegistry`: Registers custom components [frontend/app/src/StreamlitLib.test.tsx:145]().
*   `FileUploadClient`: Handles file uploads, interacting with `SessionInfo` and `StreamlitEndpoints` [frontend/app/src/StreamlitLib.test.tsx:147-157]().
*   `SessionInfo`: Provides session-specific information, mocked with `mockSessionId` [frontend/app/src/StreamlitLib.test.tsx:160-179]().
*   `Endpoints`: A mock implementation of `StreamlitEndpoints` [frontend/app/src/StreamlitLib.test.tsx:49-102]().

The `StreamlitLibExample` component also defines methods to simulate script execution lifecycle:
*   `beginScriptRun`: Sets the script run state to `RUNNING` and updates the `scriptRunId` [frontend/app/src/StreamlitLib.test.tsx:196-201]().
*   `endScriptRun`: Sets the script run state to `NOT_RUNNING` and clears stale nodes [frontend/app/src/StreamlitLib.test.tsx:208-213]().
*   `handleDeltaMsg`: Applies a `DeltaProto` message to the `AppRoot` to update the UI [frontend/app/src/StreamlitLib.test.tsx:216-228]().

### Diagram: `StreamlitLibExample` Component Structure

```mermaid
graph TD
    subgraph "StreamlitLibExample Component"
        A[StreamlitLibExample] --> B(constructor)
        B --> C(SessionInfo)
        B --> D(Endpoints)
        B --> E(WidgetStateManager)
        B --> F(FileUploadClient)
        B --> G(ComponentRegistry)
        A --> H(beginScriptRun)
        A --> I(endScriptRun)
        A --> J(handleDeltaMsg)
        J -- "Applies DeltaProto" --> K(AppRoot.applyDelta)
        E -- "formsDataChanged callback" --> A
        F -- "formsWithPendingRequestsChanged callback" --> E
    end
    C -- "mockSessionId" --> F
    D -- "buildComponentURL, buildMediaURL, etc." --> F
```
**Diagram: `StreamlitLibExample` Component Structure**

Sources:
* [frontend/app/src/StreamlitLib.test.tsx:49-102]()
* [frontend/app/src/StreamlitLib.test.tsx:125-190]()
* [frontend/app/src/StreamlitLib.test.tsx:140-143]()
* [frontend/app/src/StreamlitLib.test.tsx:145]()
* [frontend/app/src/StreamlitLib.test.tsx:147-157]()
* [frontend/app/src/StreamlitLib.test.tsx:160-179]()
* [frontend/app/src/StreamlitLib.test.tsx:196-201]()
* [frontend/app/src/StreamlitLib.test.tsx:208-213]()
* [frontend/app/src/StreamlitLib.test.tsx:216-228]()

## Coverage Tooling

Vitest integrates with coverage tools to report on test coverage. The `.oxlintrc.json` file [frontend/.oxlintrc.json]() includes rules for various plugins, including `vitest`, which helps ensure test quality. While specific coverage configuration is not detailed in the provided snippets, the presence of Vitest and ESLint rules for testing indicates that coverage is a consideration in the frontend testing strategy.

## `DefaultStreamlitEndpoints` Testing

The `DefaultStreamlitEndpoints.test.ts` file [frontend/connection/src/DefaultStreamlitEndpoints.test.ts]() tests the `DefaultStreamlitEndpoints` class [frontend/connection/src/DefaultStreamlitEndpoints.ts:59](), which is responsible for constructing URLs for various Streamlit resources (components, media, uploads).

### Diagram: `DefaultStreamlitEndpoints` Test Flow

```mermaid
graph TD
    A[DefaultStreamlitEndpoints.test.ts] --> B{Mock window.location}
    B --> C{Mock StreamlitConfig}
    C --> D{Instantiate DefaultStreamlitEndpoints}
    D -- "getServerUri: () => MOCK_SERVER_URI" --> E(buildComponentURL)
    D -- "getServerUri: () => MOCK_SERVER_URI" --> F(buildBidiComponentURL)
    D -- "getServerUri: () => MOCK_SERVER_URI" --> G(buildMediaURL)
    D -- "getServerUri: () => MOCK_SERVER_URI" --> H(buildDownloadUrl)
    E -- "Assert URL format" --> I(Expectations)
    F -- "Assert URL format" --> I
    G -- "Assert URL format" --> I
    H -- "Assert URL format" --> I
    D -- "setStaticConfigUrl" --> G
    G -- "staticConfigUrl set" --> J(Build S3 URL)
    G -- "staticConfigUrl not set" --> K(Build Streamlit-served URL)
    J --> I
    K --> I
```
**Diagram: `DefaultStreamlitEndpoints` Test Flow**

Sources:
* [frontend/connection/src/DefaultStreamlitEndpoints.test.ts]()
* [frontend/connection/src/DefaultStreamlitEndpoints.ts:59]()

The tests cover scenarios such as:
*   Handling cases where `serverURI` is undefined [frontend/connection/src/DefaultStreamlitEndpoints.test.ts:74-86]().
*   Using cached `serverURI` when disconnected [frontend/connection/src/DefaultStreamlitEndpoints.test.ts:88-107]().
*   Building URLs for components, bidi-components, media, and downloads [frontend/connection/src/DefaultStreamlitEndpoints.test.ts:111-184]().
*   Testing static connection mode for media URLs [frontend/connection/src/DefaultStreamlitEndpoints.test.ts:155-162]().

## `CameraInput` Testing

The `CameraInput.test.tsx` file (not fully provided, but referenced) would contain tests for the `CameraInput` React component [frontend/lib/src/components/widgets/CameraInput/CameraInput.tsx](). This component handles capturing images from a user's camera and uploading them.

Key aspects of testing this component would include:
*   **State management**: Verifying how `files`, `imgSrc`, `shutter`, `minShutterEffectPassed`, `clearPhotoInProgress`, and `facingMode` states are updated [frontend/lib/src/components/widgets/CameraInput/CameraInput.tsx:188-204]().
*   **File upload logic**: Testing the `toWidgetState` and `createInitialFiles` functions [frontend/lib/src/components/widgets/CameraInput/CameraInput.tsx:89-147]() and their interaction with `FileUploadClient`.
*   **User interactions**: Simulating camera capture, switching facing modes, and clearing photos.
*   **Prop handling**: Ensuring `element`, `widgetMgr`, `uploadClient`, `disabled`, and `fragmentId` props are used correctly.
*   **Mocking browser APIs**: Mocking `navigator.mediaDevices` for camera access and `fetch` for file conversion (`urltoFile`) [frontend/lib/src/components/widgets/CameraInput/CameraInput.tsx:149-153]().

## `ColumnMenu` Testing

The `ColumnMenu.test.tsx` file [frontend/lib/src/components/widgets/DataFrame/menus/ColumnMenu.test.tsx]() tests the `ColumnMenu` component [frontend/lib/src/components/widgets/DataFrame/menus/ColumnMenu.tsx](), which provides interactive features for DataFrame columns.

Tests for `ColumnMenu` cover:
*   **Rendering at correct position**: Asserting `top` and `left` styles [frontend/lib/src/components/widgets/DataFrame/menus/ColumnMenu.test.tsx:101-112]().
*   **Displaying column name and options**: Checking for "Sort ascending", "Sort descending", "Pin column", "Unpin column" [frontend/lib/src/components/widgets/DataFrame/menus/ColumnMenu.test.tsx:114-125]().
*   **Callback invocation**: Verifying `onSortColumn`, `onPinColumn`, `onUnpinColumn`, `onCloseMenu` are called on user interaction [frontend/lib/src/components/widgets/DataFrame/menus/ColumnMenu.test.tsx:144-156]().
*   **Conditional rendering**: Ensuring sort options are only shown when `onSortColumn` is defined [frontend/lib/src/components/widgets/DataFrame/menus/ColumnMenu.test.tsx:159-173]().
*   **Clipboard interaction**: Mocking `navigator.clipboard.writeText` to test copy functionality [frontend/lib/src/components/widgets/DataFrame/menus/ColumnMenu.test.tsx:45-65]().
*   **Sub-menu interactions**: Testing `FormattingMenu` and `StatisticsMenu` interactions and their dismissal behavior [frontend/lib/src/components/widgets/DataFrame/menus/ColumnMenu.tsx:101-112]().

## `Tooltip` Testing

The `Tooltip.test.tsx` file (not fully provided, but referenced) would test the `Tooltip` component [frontend/lib/src/components/shared/Tooltip/Tooltip.tsx](). This component displays contextual information on hover or focus.

Key testing areas for `Tooltip` include:
*   **Placement**: Verifying correct positioning based on `placement` prop, using `FLOATING_UI_PLACEMENT` and `REACT_ARIA_PLACEMENT` mappings [frontend/lib/src/components/shared/Tooltip/Tooltip.tsx:70-101]().
*   **Visibility**: Testing when the tooltip appears and disappears based on `onMouseEnterDelay`, `closeDelay`, and user interactions (hover, focus, click) [frontend/lib/src/components/shared/Tooltip/Tooltip.tsx:109-110]().
*   **Accessibility**: Ensuring `aria-describedby` and focus management are correct [frontend/lib/src/components/shared/Tooltip/Tooltip.tsx:199]().
*   **Interactive behavior**: Testing `dismissOnClick` and `interactive` props [frontend/lib/src/components/shared/Tooltip/Tooltip.tsx:209-211]().
*   **Context providers**: Verifying `TriggerRefContext` and `SetTriggerRefContext` are used correctly to manage trigger element references [frontend/lib/src/components/shared/Tooltip/Tooltip.tsx:119-128]().

Sources:
* [frontend/lib/src/components/shared/Tooltip/Tooltip.tsx:70-101]()
* [frontend/lib/src/components/shared/Tooltip/Tooltip.tsx:109-110]()
* [frontend/lib/src/components/shared/Tooltip/Tooltip.tsx:119-128]()
* [frontend/lib/src/components/shared/Tooltip/Tooltip.tsx:199]()
* [frontend/lib/src/components/shared/Tooltip/Tooltip.tsx:209-211]()

---

# Page: Authentication & User Info

# Authentication & User Info

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/auth.py](e2e_playwright/auth.py)
- [e2e_playwright/auth_test.py](e2e_playwright/auth_test.py)
- [e2e_playwright/shared/oidc_mock_server.py](e2e_playwright/shared/oidc_mock_server.py)
- [lib/streamlit/auth_util.py](lib/streamlit/auth_util.py)
- [lib/streamlit/commands/logo.py](lib/streamlit/commands/logo.py)
- [lib/streamlit/runtime/forward_msg_cache.py](lib/streamlit/runtime/forward_msg_cache.py)
- [lib/streamlit/runtime/media_file_manager.py](lib/streamlit/runtime/media_file_manager.py)
- [lib/streamlit/runtime/memory_media_file_storage.py](lib/streamlit/runtime/memory_media_file_storage.py)
- [lib/streamlit/runtime/memory_uploaded_file_manager.py](lib/streamlit/runtime/memory_uploaded_file_manager.py)
- [lib/streamlit/runtime/uploaded_file_manager.py](lib/streamlit/runtime/uploaded_file_manager.py)
- [lib/streamlit/user_info.py](lib/streamlit/user_info.py)
- [lib/streamlit/web/server/starlette/starlette_app_utils.py](lib/streamlit/web/server/starlette/starlette_app_utils.py)
- [lib/streamlit/web/server/starlette/starlette_auth_routes.py](lib/streamlit/web/server/starlette/starlette_auth_routes.py)
- [lib/streamlit/web/server/starlette/starlette_gzip_middleware.py](lib/streamlit/web/server/starlette/starlette_gzip_middleware.py)
- [lib/streamlit/web/server/starlette/starlette_server_config.py](lib/streamlit/web/server/starlette/starlette_server_config.py)
- [lib/tests/delta_generator_test_case.py](lib/tests/delta_generator_test_case.py)
- [lib/tests/exception_capturing_thread.py](lib/tests/exception_capturing_thread.py)
- [lib/tests/streamlit/auth_util_test.py](lib/tests/streamlit/auth_util_test.py)
- [lib/tests/streamlit/components/v2/test_bidi_presentation.py](lib/tests/streamlit/components/v2/test_bidi_presentation.py)
- [lib/tests/streamlit/components/v2/test_component_manager.py](lib/tests/streamlit/components/v2/test_component_manager.py)
- [lib/tests/streamlit/runtime/forward_msg_cache_test.py](lib/tests/streamlit/runtime/forward_msg_cache_test.py)
- [lib/tests/streamlit/runtime/media_file_manager_test.py](lib/tests/streamlit/runtime/media_file_manager_test.py)
- [lib/tests/streamlit/runtime/memory_media_file_storage_test.py](lib/tests/streamlit/runtime/memory_media_file_storage_test.py)
- [lib/tests/streamlit/user_info_test.py](lib/tests/streamlit/user_info_test.py)
- [lib/tests/streamlit/web/server/starlette/starlette_app_utils_test.py](lib/tests/streamlit/web/server/starlette/starlette_app_utils_test.py)
- [lib/tests/streamlit/web/server/starlette/starlette_auth_routes_test.py](lib/tests/streamlit/web/server/starlette/starlette_auth_routes_test.py)
- [lib/tests/streamlit/web/server/starlette/starlette_gzip_middleware_test.py](lib/tests/streamlit/web/server/starlette/starlette_gzip_middleware_test.py)
- [lib/tests/streamlit/web/server/starlette/starlette_server_config_test.py](lib/tests/streamlit/web/server/starlette/starlette_server_config_test.py)
- [lib/tests/testutil.py](lib/tests/testutil.py)

</details>



Streamlit provides a built-in authentication system based on **OpenID Connect (OIDC)** and **OAuth 2.0**. This system allows developers to secure their applications by integrating with identity providers (IdPs) like Google, Microsoft, or Okta through simple configuration in `secrets.toml`. The core of this system revolves around managing user identity, persisting authentication state via secure cookies, and exposing user metadata through the `st.user` API.

## System Architecture Overview

The authentication architecture spans the Streamlit library, the web server, and the frontend. It uses `Authlib` to handle the complexities of the OIDC flow and Starlette routes to manage redirects and callbacks.

### High-Level Flow
1.  **Initiation**: The user calls `st.login()`, which triggers a redirect message to the frontend [lib/streamlit/user_info.py:54-70]().
2.  **Redirect**: The browser is redirected to the backend `/auth/login` endpoint, which generates the provider's authorization URL [lib/streamlit/web/server/starlette/starlette_auth_routes.py:300-309]().
3.  **Callback**: After the user authenticates with the IdP, they are sent to `/oauth2callback`. The server validates the ID token and sets encrypted, chunked cookies [lib/streamlit/web/server/starlette/starlette_auth_routes.py:339-348]().
4.  **Access**: On subsequent script runs, the backend extracts user info from the cookies and populates the `ScriptRunContext`, making it available via `st.user` [lib/tests/delta_generator_test_case.py:60-71]().

### Authentication Component Relationship

The following diagram maps the natural language concepts of the auth flow to the specific code entities responsible for them.

"Auth Flow Component Mapping"
```mermaid
graph TD
    subgraph "Application Layer"
        stUser["st.user"] --> UserInfoProxy["UserInfoProxy"]
        stLogin["st.login"] --> userInfoLogin["user_info.py:login()"]
    end

    subgraph "Server Layer (Starlette)"
        starletteAuthRoutes["starlette_auth_routes.py"]
        authLoginRoute["/auth/login (Route)"]
        oauthCallbackRoute["/oauth2callback (Route)"]
        authLogoutRoute["/auth/logout (Route)"]

        starletteAuthRoutes -- "Defines" --> authLoginRoute
        starletteAuthRoutes -- "Defines" --> oauthCallbackRoute
        starletteAuthRoutes -- "Defines" --> authLogoutRoute

        authLoginRoute --> createOAuthClient["_create_oauth_client()"]
        oauthCallbackRoute --> setAuthCookie["_set_auth_cookie()"]
        authLogoutRoute --> deleteAuthCookies["_delete_auth_cookies()"]
    end

    subgraph "Utilities & State"
        authUtil["auth_util.py"]
        authCache["AuthCache"]
        scriptRunContext["ScriptRunContext"]
        userInfoType["UserInfoType"]

        authUtil --> authCache
        scriptRunContext --> userInfoType
    end

    userInfoLogin -- "Redirect Message" --> authLoginRoute
    oauthCallbackRoute -- "Populate" --> scriptRunContext
    UserInfoProxy -- "Read From" --> scriptRunContext

    style stUser stroke-dasharray: 5 5
    style stLogin stroke-dasharray: 5 5
```
Sources: [lib/streamlit/user_info.py:246-260](), [lib/streamlit/web/server/starlette/starlette_auth_routes.py:300-309](), [lib/streamlit/auth_util.py:49-53](), [lib/streamlit/web/server/starlette/starlette_auth_routes.py:339-348](), [lib/streamlit/web/server/starlette/starlette_auth_routes.py:400-408]()

## OAuth & OIDC Integration

Streamlit leverages the `Authlib` library to implement OIDC. The integration is managed primarily through `starlette_auth_routes.py`, which defines the HTTP endpoints required for the handshake.

*   **Configuration**: Authentication settings are defined in the `[auth]` section of `secrets.toml`, including `client_id`, `client_secret`, and `server_metadata_url` [lib/streamlit/user_info.py:156-161](). The `_AuthlibConfig` class adapts Streamlit's nested secrets structure to Authlib's flat configuration format [lib/streamlit/web/server/starlette/starlette_auth_routes.py:110-143]().
*   **Token Handling**: The system can optionally expose `id` and `access` tokens to the app script if configured via `expose_tokens` [lib/streamlit/auth_util.py:104-126]().
*   **Cookie Management**: Because OIDC tokens can exceed standard cookie size limits (4KB), Streamlit implements a "chunking" mechanism to split large encrypted payloads across multiple cookies [lib/streamlit/auth_util.py:38-41](), [lib/streamlit/web/server/starlette/starlette_auth_routes.py:178-188]().

For details, see [OAuth & OIDC Integration](#19.1).

## User Info & Identity

The `st.user` object (an instance of `UserInfoProxy`) provides a dictionary-like interface to the current user's identity.

| Attribute / Method | Description | Source |
| :--- | :--- | :--- |
| `st.user.email` | Returns the user's email address from the OIDC claim. | [lib/streamlit/user_info.py:277-283]() |
| `st.user.is_logged_in` | Boolean indicating if a valid auth session exists. | [lib/streamlit/user_info.py:262-275]() |
| `st.user.tokens` | Access to OIDC tokens (if `expose_tokens` is enabled). | [lib/streamlit/user_info.py:214-230]() |
| `st.login()` | Redirects the user to the identity provider. | [lib/streamlit/user_info.py:54-61]() |
| `st.logout()` | Clears auth cookies and redirects to the logout endpoint. | [lib/streamlit/user_info.py:175-185]() |

### Data Flow: From Cookie to Script
The following diagram illustrates how identity data moves from the browser's storage into the user's script execution environment.

"User Identity Data Pipeline"
```mermaid
sequenceDiagram
    participant B as Browser (Cookies)
    participant S as Starlette Server
    participant R as ScriptRunner
    participant U as User Script (st.user)

    B->>S: Request with _streamlit_user cookies
    S->>S: starlette_auth_routes.py:_get_auth_cookies()
    S->>S: Decode & Decrypt (server.cookieSecret)
    S->>R: Initialize ScriptRunContext(user_info=data)
    R->>U: Execute Script
    U->>R: Request st.user.email
    R-->>U: Return data["email"]
```
Sources: [lib/streamlit/web/server/starlette/starlette_auth_routes.py:186-193](), [lib/tests/delta_generator_test_case.py:60-71](), [lib/streamlit/user_info.py:246-260]()

## User Credentials & Activation

Beyond OIDC authentication, Streamlit maintains a legacy `Credentials` system primarily used for developer identification, telemetry opt-in, and "headless" mode configuration.

*   **Credentials Class**: Manages the `credentials.toml` file, which typically stores a generated `installationId` and the user's email for telemetry purposes.
*   **Activation Flow**: When a developer first runs Streamlit, they are prompted for an email. This flow is managed by the `Credentials` singleton.
*   **Headless Mode**: In CI/CD or containerized environments, Streamlit can run in "headless" mode, which bypasses browser-opening logic and activation prompts.

For details, see [User Credentials & Activation](#19.2).

## Internal Utilities

Several utility modules support the authentication infrastructure:

*   **`auth_util.py`**: Contains shared logic for URL building (e.g., `build_logout_url`), cookie chunking, and validating configuration from secrets [lib/streamlit/auth_util.py:1-29]().
*   **`starlette_auth_routes.py`**: Provides the Starlette-specific routes and handlers for the OAuth/OIDC flow, including `_create_oauth_client` and cookie management functions [lib/streamlit/web/server/starlette/starlette_auth_routes.py:1-17]().
*   **`starlette_server_config.py`**: Defines constants like `USER_COOKIE_NAME` (`_streamlit_user`) and `TOKENS_COOKIE_NAME` (`_streamlit_user_tokens`) [lib/streamlit/web/server/starlette/starlette_server_config.py:1-13]().

Sources: [lib/streamlit/user_info.py](), [lib/streamlit/auth_util.py](), [lib/streamlit/web/server/starlette/starlette_auth_routes.py](), [lib/streamlit/web/server/starlette/starlette_server_config.py]().

---

# Page: OAuth & OIDC Integration

# OAuth & OIDC Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/auth.py](e2e_playwright/auth.py)
- [e2e_playwright/auth_test.py](e2e_playwright/auth_test.py)
- [e2e_playwright/shared/oidc_mock_server.py](e2e_playwright/shared/oidc_mock_server.py)
- [lib/streamlit/auth_util.py](lib/streamlit/auth_util.py)
- [lib/streamlit/web/server/starlette/starlette_app_utils.py](lib/streamlit/web/server/starlette/starlette_app_utils.py)
- [lib/streamlit/web/server/starlette/starlette_auth_routes.py](lib/streamlit/web/server/starlette/starlette_auth_routes.py)
- [lib/streamlit/web/server/starlette/starlette_gzip_middleware.py](lib/streamlit/web/server/starlette/starlette_gzip_middleware.py)
- [lib/streamlit/web/server/starlette/starlette_server_config.py](lib/streamlit/web/server/starlette/starlette_server_config.py)
- [lib/tests/streamlit/auth_util_test.py](lib/tests/streamlit/auth_util_test.py)
- [lib/tests/streamlit/components/v2/test_bidi_presentation.py](lib/tests/streamlit/components/v2/test_bidi_presentation.py)
- [lib/tests/streamlit/components/v2/test_component_manager.py](lib/tests/streamlit/components/v2/test_component_manager.py)
- [lib/tests/streamlit/web/server/starlette/starlette_app_utils_test.py](lib/tests/streamlit/web/server/starlette/starlette_app_utils_test.py)
- [lib/tests/streamlit/web/server/starlette/starlette_auth_routes_test.py](lib/tests/streamlit/web/server/starlette/starlette_auth_routes_test.py)
- [lib/tests/streamlit/web/server/starlette/starlette_gzip_middleware_test.py](lib/tests/streamlit/web/server/starlette/starlette_gzip_middleware_test.py)
- [lib/tests/streamlit/web/server/starlette/starlette_server_config_test.py](lib/tests/streamlit/web/server/starlette/starlette_server_config_test.py)

</details>



The OAuth and OpenID Connect (OIDC) integration in Streamlit provides a standardized way for applications to authenticate users against third-party identity providers (e.g., Google, Microsoft, Okta). This system handles the complex redirection logic, state management, and token validation required for secure authentication, surfacing user identity information directly within the Streamlit execution context.

## System Architecture

The authentication system is split between a high-level Python API for script developers and a backend implementation using Starlette routes integrated with the `Authlib` library.

### Core Components

1.  **User API (`st.login`, `st.logout`, `st.user`)**: The primary interface for developers to trigger authentication flows and access user metadata [e2e_playwright/auth.py:19-38]().
2.  **Auth Utilities (`auth_util.py`)**: Centralized logic for configuration parsing, cookie management (including chunking for large tokens), and URL building [lib/streamlit/auth_util.py:17-33]().
3.  **Starlette Auth Routes (`starlette_auth_routes.py`)**: Starlette routes that implement the OIDC protocol endpoints (`/auth/login`, `/auth/logout`, and the callback) [lib/streamlit/web/server/starlette/starlette_auth_routes.py:58-60]().
4.  **Authlib Integration**: Streamlit uses `authlib.integrations.starlette_client` for OAuth/OIDC client functionality, with a custom `StreamlitStarletteOAuth2App` to enforce PKCE S256 if supported [lib/streamlit/web/server/starlette/starlette_auth_routes.py:88-108]().

### Authentication Data Flow

The following diagram illustrates the lifecycle of an authentication request from the user script to the identity provider and back.

**Diagram: OAuth Authentication Flow**
```mermaid
sequenceDiagram
    participant U as User Browser
    participant S as ScriptRunner (st.login)
    participant B as Starlette Server (Auth Routes)
    participant IDP as OIDC Provider (e.g. Google)

    U->>S: Renders Login Button
    S->>B: Triggers /auth/login (via HTTP redirect)
    U->>B: GET /auth/login?provider=... (AuthLoginRoute)
    B->>B: _create_oauth_client(provider)
    B-->>U: HTTP 302 Redirect to IDP Authorization URL
    U->>IDP: Authenticates User
    IDP-->>U: HTTP 302 Redirect to /oauth2callback?code=...
    U->>B: GET /oauth2callback (AuthCallbackRoute)
    B->>IDP: Exchange Code for Tokens (fetch_access_token)
    IDP-->>B: ID Token + Access Token
    B->>B: _set_auth_cookie(user_info, tokens)
    B-->>U: HTTP 302 Redirect to App Root (/)
    U->>S: New Session with UserInfo in ScriptRunContext
```
Sources: [e2e_playwright/auth.py:19-22](), [lib/streamlit/web/server/starlette/starlette_auth_routes.py:15-16](), [lib/streamlit/web/server/starlette/starlette_auth_routes.py:58-60](), [lib/streamlit/web/server/starlette/starlette_auth_routes.py:88-108](), [lib/streamlit/web/server/starlette/starlette_auth_routes.py:164-188]()

## Configuration and Secrets

Authentication is configured via the `[auth]` section in `.streamlit/secrets.toml`. Streamlit automatically enables CORS and XSRF protection when this section is present.

| Secret Key | Description |
| :--- | :--- |
| `redirect_uri` | The absolute URL of the app ending in `/oauth2callback` [lib/streamlit/auth_util.py:139-153](). |
| `cookie_secret` | Secret key used to sign the authentication cookies [lib/streamlit/auth_util.py:89-96](). |
| `expose_tokens` | List containing `"id"` and/or `"access"` to make tokens available in `st.user` [lib/streamlit/auth_util.py:108-126](). |
| `client_id` | OAuth 2.0 Client ID from the provider [lib/streamlit/web/server/starlette/starlette_auth_routes.py:76-83](). |
| `server_metadata_url` | The `.well-known/openid-configuration` URL [lib/streamlit/web/server/starlette/starlette_auth_routes.py:76-83](). |

Sources: [lib/streamlit/auth_util.py:99-126](), [lib/streamlit/auth_util.py:133-153](), [lib/streamlit/web/server/starlette/starlette_auth_routes.py:74-83]()

## Token Handling and Cookies

Streamlit stores identity and token information in encrypted, signed cookies. Because OIDC tokens (especially ID tokens) can exceed the 4KB limit of a single HTTP cookie, Streamlit implements a chunking mechanism.

### Cookie Management
*   **`USER_COOKIE_NAME` (`_streamlit_user`)**: Stores user profile information (email, name, etc.) [lib/streamlit/web/server/starlette/starlette_server_config.py:30]().
*   **`TOKENS_COOKIE_NAME` (`_streamlit_user_tokens`)**: Stores the actual JWTs (ID/Access tokens) if configured for exposure [lib/streamlit/web/server/starlette/starlette_server_config.py:32]().
*   **Chunking**: `set_cookie_with_chunks` splits large payloads into multiple cookies (e.g., `_streamlit_user.0`, `_streamlit_user.1`) and `get_cookie_with_chunks` reassembles them [lib/streamlit/auth_util.py:32-33](), [lib/streamlit/auth_util.py:400-420](), [lib/streamlit/auth_util.py:423-443]().

Sources: [lib/streamlit/auth_util.py:29-35](), [lib/streamlit/auth_util.py:400-443](), [lib/streamlit/web/server/starlette/starlette_server_config.py:30-32]()

## Integration with AppSession

When a user accesses a Streamlit app, the web server extracts identity information from the signed cookies and populates the `UserInfoType` dictionary. This dictionary is then passed into the `ScriptRunContext` for every script execution.

**Diagram: Context Propagation**
```mermaid
graph TD
    subgraph "Web Server Layer"
        AuthCallbackRoute["AuthCallbackRoute (starlette_auth_routes.py)"] -->|Parses Tokens| UserInfoDict["UserInfo (Dict)"]
        UserInfoDict -->|Sets Signed Cookies| BrowserStorage["Browser Storage (USER_COOKIE_NAME, TOKENS_COOKIE_NAME)"]
    end

    subgraph "Session Layer"
        BrowserStorage -->|HTTP Request| WebSocketConnection["WebSocket / Connection"]
        WebSocketConnection -->|Extracts UserInfo| AppSession["AppSession"]
    end

    subgraph "Execution Layer"
        AppSession -->|Initializes| ScriptRunContext["ScriptRunContext"]
        ScriptRunContext -->|Injected into| ScriptRunner["ScriptRunner"]
        ScriptRunner -->|Accessed via| StUser["st.user (UserInfoProxy)"]
    end

    UserInfoType["UserInfoType (lib/streamlit/user_info.py)"] --- UserInfoDict
    ScriptRunContextClass["ScriptRunContext (lib/streamlit/runtime/scriptrunner_utils/script_run_context.py)"] --- ScriptRunContext
    UserInfoProxyClass["UserInfoProxy (lib/streamlit/user_info.py)"] --- StUser
```
Sources: [lib/streamlit/web/server/starlette/starlette_auth_routes.py:164-188](), [lib/streamlit/user_info.py:120-150]()

## Key Classes and Functions

### `create_auth_routes`
This function in `starlette_auth_routes.py` is responsible for creating the Starlette `Route` objects for authentication. It takes a `base_url_path` and returns a list of routes for login, logout, and the OAuth callback [lib/streamlit/web/server/starlette/starlette_auth_routes.py:630-648]().

### `AuthLoginRoute`
Handles the `/auth/login` route. It parses the `provider` argument (encoded as a JWT for security), creates an OAuth client via `_create_oauth_client`, and triggers the `authorize_redirect` [lib/streamlit/web/server/starlette/starlette_auth_routes.py:300-329]().

### `AuthCallbackRoute`
Handles the `/oauth2callback` route. It performs the following:
1.  Calls `authorize_access_token` to exchange the authorization code for tokens [lib/streamlit/web/server/starlette/starlette_auth_routes.py:332-369]().
2.  Parses the `id_token` to extract user claims [lib/streamlit/web/server/starlette/starlette_auth_routes.py:371-380]().
3.  Calculates the cookie expiration (defaulting to 30 days) [lib/streamlit/web/server/starlette/starlette_server_config.py:34]().
4.  Sets the signed cookies using `_set_auth_cookie` and redirects the user back to the application root [lib/streamlit/web/server/starlette/starlette_auth_routes.py:164-188](), [lib/streamlit/web/server/starlette/starlette_auth_routes.py:382-383]().

### `AuthLogoutRoute`
Handles the `/auth/logout` route. It clears the local auth cookies and, if the OIDC provider supports it, redirects the user to the provider's `end_session_endpoint` to perform a global logout [lib/streamlit/web/server/starlette/starlette_auth_routes.py:400-429]().

### `StreamlitStarletteOAuth2App`
A custom class extending `authlib.integrations.starlette_client.StarletteOAuth2App`. It overrides `load_server_metadata` to enforce `S256` PKCE (Proof Key for Code Exchange) if the provider's metadata indicates support, enhancing security [lib/streamlit/web/server/starlette/starlette_auth_routes.py:88-108]().

### `_AuthlibConfig`
An adapter class that allows `Authlib` to consume Streamlit's nested `secrets.toml` configuration (e.g., `[auth.google] client_id=...`) by flattening it into the `KEY_PARAM` format `Authlib` expects (e.g., `GOOGLE_CLIENT_ID`) [lib/streamlit/web/server/starlette/starlette_auth_routes.py:110-142]().

Sources: [lib/streamlit/web/server/starlette/starlette_auth_routes.py:88-142](), [lib/streamlit/web/server/starlette/starlette_auth_routes.py:164-188](), [lib/streamlit/web/server/starlette/starlette_auth_routes.py:300-429](), [lib/streamlit/web/server/starlette/starlette_auth_routes.py:630-648](), [lib/streamlit/web/server/starlette/starlette_server_config.py:34]()

---

# Page: User Credentials & Activation

# User Credentials & Activation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/e2e_playwright.mdc](.cursor/rules/e2e_playwright.mdc)
- [.cursor/rules/python_lib.mdc](.cursor/rules/python_lib.mdc)
- [.cursor/rules/python_tests.mdc](.cursor/rules/python_tests.mdc)
- [.github/instructions/e2e_playwright.instructions.md](.github/instructions/e2e_playwright.instructions.md)
- [.github/instructions/python_lib.instructions.md](.github/instructions/python_lib.instructions.md)
- [.github/instructions/python_tests.instructions.md](.github/instructions/python_tests.instructions.md)
- [e2e_playwright/AGENTS.md](e2e_playwright/AGENTS.md)
- [e2e_playwright/load_testing/README.md](e2e_playwright/load_testing/README.md)
- [frontend/README.md](frontend/README.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-packaged-components.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-packaged-components.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-state-sync.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-state-sync.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-theme-css-variables.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-theme-css-variables.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-troubleshooting.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-troubleshooting.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/cli.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/cli.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/code-organization.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/code-organization.md)
- [lib/streamlit/AGENTS.md](lib/streamlit/AGENTS.md)
- [lib/streamlit/commands/logo.py](lib/streamlit/commands/logo.py)
- [lib/streamlit/config_option.py](lib/streamlit/config_option.py)
- [lib/streamlit/config_util.py](lib/streamlit/config_util.py)
- [lib/streamlit/elements/form.py](lib/streamlit/elements/form.py)
- [lib/streamlit/elements/lib/policies.py](lib/streamlit/elements/lib/policies.py)
- [lib/streamlit/errors.py](lib/streamlit/errors.py)
- [lib/streamlit/runtime/credentials.py](lib/streamlit/runtime/credentials.py)
- [lib/streamlit/runtime/forward_msg_cache.py](lib/streamlit/runtime/forward_msg_cache.py)
- [lib/streamlit/runtime/media_file_manager.py](lib/streamlit/runtime/media_file_manager.py)
- [lib/streamlit/runtime/memory_media_file_storage.py](lib/streamlit/runtime/memory_media_file_storage.py)
- [lib/streamlit/runtime/memory_uploaded_file_manager.py](lib/streamlit/runtime/memory_uploaded_file_manager.py)
- [lib/streamlit/runtime/metrics_util.py](lib/streamlit/runtime/metrics_util.py)
- [lib/streamlit/runtime/state/session_state_proxy.py](lib/streamlit/runtime/state/session_state_proxy.py)
- [lib/streamlit/runtime/uploaded_file_manager.py](lib/streamlit/runtime/uploaded_file_manager.py)
- [lib/streamlit/user_info.py](lib/streamlit/user_info.py)
- [lib/streamlit/web/bootstrap.py](lib/streamlit/web/bootstrap.py)
- [lib/streamlit/web/cli.py](lib/streamlit/web/cli.py)
- [lib/tests/AGENTS.md](lib/tests/AGENTS.md)
- [lib/tests/delta_generator_test_case.py](lib/tests/delta_generator_test_case.py)
- [lib/tests/exception_capturing_thread.py](lib/tests/exception_capturing_thread.py)
- [lib/tests/streamlit/config_option_test.py](lib/tests/streamlit/config_option_test.py)
- [lib/tests/streamlit/config_util_test.py](lib/tests/streamlit/config_util_test.py)
- [lib/tests/streamlit/elements/element_policies_test.py](lib/tests/streamlit/elements/element_policies_test.py)
- [lib/tests/streamlit/errors_test.py](lib/tests/streamlit/errors_test.py)
- [lib/tests/streamlit/form_test.py](lib/tests/streamlit/form_test.py)
- [lib/tests/streamlit/runtime/credentials_test.py](lib/tests/streamlit/runtime/credentials_test.py)
- [lib/tests/streamlit/runtime/forward_msg_cache_test.py](lib/tests/streamlit/runtime/forward_msg_cache_test.py)
- [lib/tests/streamlit/runtime/media_file_manager_test.py](lib/tests/streamlit/runtime/media_file_manager_test.py)
- [lib/tests/streamlit/runtime/memory_media_file_storage_test.py](lib/tests/streamlit/runtime/memory_media_file_storage_test.py)
- [lib/tests/streamlit/runtime/metrics_util_test.py](lib/tests/streamlit/runtime/metrics_util_test.py)
- [lib/tests/streamlit/typing/README.md](lib/tests/streamlit/typing/README.md)
- [lib/tests/streamlit/typing/feedback_types.py](lib/tests/streamlit/typing/feedback_types.py)
- [lib/tests/streamlit/user_info_test.py](lib/tests/streamlit/user_info_test.py)
- [lib/tests/streamlit/web/bootstrap_test.py](lib/tests/streamlit/web/bootstrap_test.py)
- [lib/tests/streamlit/web/cli_test.py](lib/tests/streamlit/web/cli_test.py)
- [lib/tests/testutil.py](lib/tests/testutil.py)

</details>



The user credentials and activation system in Streamlit manages user identity (via email), activation state, and telemetry opt-in. It is primarily centered around the `Credentials` class and the CLI-driven activation flow.

## The Credentials Class

The `Credentials` class is a singleton responsible for loading, saving, and verifying user credentials stored on the local filesystem.

### Key Class Definition
The class is defined in `streamlit.runtime.credentials.py` [lib/streamlit/runtime/credentials.py:114-114](). It manages an `_Activation` named tuple which contains the user's email and a validity flag [lib/streamlit/runtime/credentials.py:39-42]().

### Configuration Paths
Credentials are saved in a TOML file located at:
*   **Windows:** `%userprofile%/.streamlit/config.toml` [lib/streamlit/runtime/credentials.py:33-34]()
*   **Linux/macOS:** `~/.streamlit/config.toml` [lib/streamlit/runtime/credentials.py:35-35]()

### Implementation Details
| Function | Description |
| :--- | :--- |
| `get_current()` | Returns the singleton instance, initializing it if necessary [lib/streamlit/runtime/credentials.py:120-125](). |
| `load(auto_resolve)` | Reads the TOML file. If `auto_resolve` is True and the file is missing, it triggers the activation flow [lib/streamlit/runtime/credentials.py:142-176](). |
| `save()` | Persists the current activation email to the TOML file and sends it to the telemetry endpoint [lib/streamlit/runtime/credentials.py:206-228](). |
| `activate()` | Prompts the user for an email via the CLI and saves the result [lib/streamlit/runtime/credentials.py:229-231](). |

Sources:
[lib/streamlit/runtime/credentials.py:32-42]()
[lib/streamlit/runtime/credentials.py:114-231]()

## Activation Flow

The activation flow ensures that a user is "activated" before running a Streamlit app. This process is often the first interaction a user has with the CLI.

### CLI Integration
The `streamlit run` command calls `check_credentials()` [lib/streamlit/web/cli.py:31-31](), which internally invokes `Credentials.get_current()._check_activated()` [lib/streamlit/runtime/credentials.py:178-190]().

### Natural Language to Code Entity Mapping: Activation
The following diagram maps the conceptual "Activation" steps to the specific code entities involved in the backend.

**Diagram: Activation Sequence**
```mermaid
sequenceDiagram
    participant User as "User CLI"
    participant CLI as "streamlit.web.cli:main_run"
    participant Cred as "streamlit.runtime.credentials:Credentials"
    participant File as "config.toml"

    User->>CLI: streamlit run app.py
    CLI->>Cred: check_credentials()
    Cred->>Cred: load(auto_resolve=True)
    alt Credentials Exist
        Cred->>File: open()
        File-->>Cred: email data
    else Credentials Missing
        Cred->>User: email_prompt()
        User-->>Cred: user@example.com
        Cred->>File: save()
        Cred->>Cred: _send_email()
    end
```
Sources:
[lib/streamlit/web/cli.py:31]()
[lib/streamlit/web/cli.py:198-202]()
[lib/streamlit/runtime/credentials.py:44-61]()
[lib/streamlit/runtime/credentials.py:142-162]()

## Headless Mode and Telemetry

Streamlit's behavior regarding credentials and telemetry changes based on whether it is running in "headless" mode (e.g., in a CI/CD environment or a Docker container).

### Headless Behavior
When the config option `server.headless` is set to `true`, Streamlit suppresses interactive prompts. Instead of asking for an email, it logs a message regarding usage statistics collection [lib/streamlit/runtime/credentials.py:64-66](). The `bootstrap._on_server_start` function checks this configuration option to determine whether to open a browser [lib/streamlit/web/bootstrap.py:179-184]().

### Telemetry Opt-in
Telemetry is controlled by the `browser.gatherUsageStats` configuration option [lib/streamlit/runtime/credentials.py:65-65]().
*   **Email Submission:** When a user provides an email during activation, it is sent to `https://data.streamlit.io/metrics.json` [lib/streamlit/runtime/credentials.py:78-81]().
*   **Event Type:** The event is recorded as `submittedEmail` with a unique `messageId` [lib/streamlit/runtime/credentials.py:96-97]().
*   **`gather_metrics` decorator**: The `gather_metrics` decorator [lib/streamlit/runtime/metrics_util.py:51]() is used on public `st.*` APIs to collect usage statistics. This decorator ensures that metrics are only gathered if `gather_usage_stats` is enabled in the script run context [lib/streamlit/runtime/metrics_util.py:370-371]().

### Data Flow: Telemetry Reporting
The diagram below illustrates how user identity data flows from the CLI input to the remote metrics server.

**Diagram: Telemetry Data Flow**
```mermaid
graph TD
    subgraph "Local Environment"
        A["email_prompt()"] --> B["Credentials.activate()"]
        B --> C["Credentials.save()"]
        C --> D["_send_email(email)"]
    end

    subgraph "Remote Infrastructure"
        D --> E["data.streamlit.io/metrics.json"]
        E --> F["Post Metrics Data"]
    end

    style A fill:none,stroke-dasharray: 5 5
    style F fill:none,stroke-dasharray: 5 5
```
Sources:
[lib/streamlit/runtime/credentials.py:44-61]()
[lib/streamlit/runtime/credentials.py:69-112]()
[lib/streamlit/runtime/metrics_util.py:51]()
[lib/streamlit/runtime/metrics_util.py:370-371]()
[lib/streamlit/web/bootstrap.py:179-184]()

## `st.user_info`

The `st.user_info` object provides access to information about the currently logged-in user. This object is an instance of `UserInfoType` [lib/streamlit/user_info.py:49](), which is a `TypedDict` containing `email`, `user_id`, and `raw_user_info` [lib/streamlit/runtime/scriptrunner_utils/script_run_context.py:100-103]().

### Accessing User Information
The `st.user_info` object is retrieved from the current script run context [lib/streamlit/user_info.py:309-310](). If no user is logged in, `st.user_info` will be `None` [lib/streamlit/user_info.py:311-312]().

### `st.login()` and `st.logout()`
Streamlit provides `st.login()` [lib/streamlit/user_info.py:59-59]() and `st.logout()` [lib/streamlit/user_info.py:550-550]() functions to manage user authentication. These functions initiate the OAuth/OIDC flow and clear user session data, respectively. `st.login()` is decorated with `gather_metrics("login")` [lib/streamlit/user_info.py:58]() to track usage.

### Natural Language to Code Entity Mapping: `st.user_info`
The following diagram illustrates the flow of user information from the authentication system to the `st.user_info` object.

**Diagram: `st.user_info` Data Flow**
```mermaid
graph TD
    A[User Authentication] --> B{Authentication Success?}
    B -- Yes --> C[Generate UserInfoType]
    C --> D[Store in ScriptRunContext]
    D --> E[st.user_info]
    E --> F[User App Script]

    B -- No --> G[st.user_info is None]
```
Sources:
[lib/streamlit/user_info.py:49]()
[lib/streamlit/user_info.py:58-59]()
[lib/streamlit/user_info.py:309-312]()
[lib/streamlit/user_info.py:550-550]()
[lib/streamlit/runtime/scriptrunner_utils/script_run_context.py:100-103]()

## Key Functions and Utilities

*   **`_verify_email(email)`**: Validates the format of the provided email string.
*   **`_get_credential_file_path()`**: Determines the platform-specific path for the credentials file [lib/streamlit/runtime/credentials.py:32-36]().
*   **`_exit(message)`**: Prints an error message and terminates the process if activation fails [lib/streamlit/runtime/credentials.py:186-189]().

Sources:
[lib/streamlit/runtime/credentials.py:15-231]()
[lib/streamlit/web/cli.py:30-31]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [e2e_playwright/__snapshots__/linux/st_markdown_test/st_markdown-unsafe_allow_html_with_help[webkit].png](e2e_playwright/__snapshots__/linux/st_markdown_test/st_markdown-unsafe_allow_html_with_help[webkit].png)
- [e2e_playwright/hello_app_test.py](e2e_playwright/hello_app_test.py)
- [e2e_playwright/st_dialog.py](e2e_playwright/st_dialog.py)
- [e2e_playwright/st_dialog_test.py](e2e_playwright/st_dialog_test.py)
- [e2e_playwright/st_fragment_key_rerun.py](e2e_playwright/st_fragment_key_rerun.py)
- [e2e_playwright/st_fragment_key_rerun_fast_reruns_disabled.py](e2e_playwright/st_fragment_key_rerun_fast_reruns_disabled.py)
- [e2e_playwright/st_fragment_key_rerun_fast_reruns_disabled_test.py](e2e_playwright/st_fragment_key_rerun_fast_reruns_disabled_test.py)
- [e2e_playwright/st_fragment_key_rerun_test.py](e2e_playwright/st_fragment_key_rerun_test.py)
- [e2e_playwright/st_status.py](e2e_playwright/st_status.py)
- [e2e_playwright/st_status_test.py](e2e_playwright/st_status_test.py)
- [frontend/app/src/App.test.tsx](frontend/app/src/App.test.tsx)
- [frontend/app/src/App.tsx](frontend/app/src/App.tsx)
- [frontend/app/src/components/AppView/AppView.test.tsx](frontend/app/src/components/AppView/AppView.test.tsx)
- [frontend/app/src/components/AppView/AppView.tsx](frontend/app/src/components/AppView/AppView.tsx)
- [frontend/app/src/components/AppView/styled-components.ts](frontend/app/src/components/AppView/styled-components.ts)
- [frontend/app/src/components/Sidebar/Sidebar.test.tsx](frontend/app/src/components/Sidebar/Sidebar.test.tsx)
- [frontend/app/src/components/Sidebar/Sidebar.tsx](frontend/app/src/components/Sidebar/Sidebar.tsx)
- [frontend/app/src/components/Sidebar/styled-components.ts](frontend/app/src/components/Sidebar/styled-components.ts)
- [frontend/app/src/components/Sidebar/utils.test.ts](frontend/app/src/components/Sidebar/utils.test.ts)
- [frontend/app/src/components/Sidebar/utils.ts](frontend/app/src/components/Sidebar/utils.ts)
- [frontend/app/src/components/StreamlitContextProvider.tsx](frontend/app/src/components/StreamlitContextProvider.tsx)
- [frontend/lib/src/components/core/SidebarConfigContext.tsx](frontend/lib/src/components/core/SidebarConfigContext.tsx)
- [frontend/lib/src/components/elements/Dialog/Dialog.test.tsx](frontend/lib/src/components/elements/Dialog/Dialog.test.tsx)
- [frontend/lib/src/components/elements/Dialog/Dialog.tsx](frontend/lib/src/components/elements/Dialog/Dialog.tsx)
- [frontend/lib/src/components/elements/Markdown/Markdown.test.tsx](frontend/lib/src/components/elements/Markdown/Markdown.test.tsx)
- [frontend/lib/src/components/elements/Markdown/Markdown.tsx](frontend/lib/src/components/elements/Markdown/Markdown.tsx)
- [frontend/lib/src/hostComm/HostCommunicationManager.test.tsx](frontend/lib/src/hostComm/HostCommunicationManager.test.tsx)
- [frontend/lib/src/hostComm/HostCommunicationManager.tsx](frontend/lib/src/hostComm/HostCommunicationManager.tsx)
- [frontend/lib/src/hostComm/types.ts](frontend/lib/src/hostComm/types.ts)
- [frontend/lib/src/index.ts](frontend/lib/src/index.ts)
- [frontend/lib/src/test_util.tsx](frontend/lib/src/test_util.tsx)
- [frontend/lib/src/theme/primitives/sizes.ts](frontend/lib/src/theme/primitives/sizes.ts)
- [frontend/lib/src/util/utils.test.ts](frontend/lib/src/util/utils.test.ts)
- [frontend/lib/src/util/utils.ts](frontend/lib/src/util/utils.ts)
- [lib/streamlit/__init__.py](lib/streamlit/__init__.py)
- [lib/streamlit/cursor.py](lib/streamlit/cursor.py)
- [lib/streamlit/delta_generator.py](lib/streamlit/delta_generator.py)
- [lib/streamlit/elements/alert.py](lib/streamlit/elements/alert.py)
- [lib/streamlit/elements/dialog_decorator.py](lib/streamlit/elements/dialog_decorator.py)
- [lib/streamlit/elements/heading.py](lib/streamlit/elements/heading.py)
- [lib/streamlit/elements/json.py](lib/streamlit/elements/json.py)
- [lib/streamlit/elements/lib/dialog.py](lib/streamlit/elements/lib/dialog.py)
- [lib/streamlit/elements/lib/mutable_status_container.py](lib/streamlit/elements/lib/mutable_status_container.py)
- [lib/streamlit/elements/markdown.py](lib/streamlit/elements/markdown.py)
- [lib/streamlit/elements/progress.py](lib/streamlit/elements/progress.py)
- [lib/streamlit/elements/spinner.py](lib/streamlit/elements/spinner.py)
- [lib/streamlit/elements/text.py](lib/streamlit/elements/text.py)
- [lib/streamlit/elements/write.py](lib/streamlit/elements/write.py)
- [lib/streamlit/git_util.py](lib/streamlit/git_util.py)
- [lib/streamlit/logger.py](lib/streamlit/logger.py)
- [lib/streamlit/runtime/caching/hashing.py](lib/streamlit/runtime/caching/hashing.py)
- [lib/streamlit/runtime/fragment.py](lib/streamlit/runtime/fragment.py)
- [lib/streamlit/runtime/pages_manager.py](lib/streamlit/runtime/pages_manager.py)
- [lib/streamlit/runtime/parallel_coordinator.py](lib/streamlit/runtime/parallel_coordinator.py)
- [lib/streamlit/runtime/scriptrunner/__init__.py](lib/streamlit/runtime/scriptrunner/__init__.py)
- [lib/streamlit/runtime/scriptrunner/script_runner.py](lib/streamlit/runtime/scriptrunner/script_runner.py)
- [lib/streamlit/runtime/scriptrunner_utils/script_requests.py](lib/streamlit/runtime/scriptrunner_utils/script_requests.py)
- [lib/streamlit/runtime/scriptrunner_utils/script_run_context.py](lib/streamlit/runtime/scriptrunner_utils/script_run_context.py)
- [lib/streamlit/runtime/scriptrunner_utils/script_run_context_attr.py](lib/streamlit/runtime/scriptrunner_utils/script_run_context_attr.py)
- [lib/streamlit/runtime/state/__init__.py](lib/streamlit/runtime/state/__init__.py)
- [lib/streamlit/runtime/state/common.py](lib/streamlit/runtime/state/common.py)
- [lib/streamlit/runtime/state/safe_session_state.py](lib/streamlit/runtime/state/safe_session_state.py)
- [lib/streamlit/runtime/state/session_state.py](lib/streamlit/runtime/state/session_state.py)
- [lib/streamlit/runtime/state/widgets.py](lib/streamlit/runtime/state/widgets.py)
- [lib/streamlit/source_util.py](lib/streamlit/source_util.py)
- [lib/streamlit/string_util.py](lib/streamlit/string_util.py)
- [lib/streamlit/type_util.py](lib/streamlit/type_util.py)
- [lib/tests/streamlit/cursor_test.py](lib/tests/streamlit/cursor_test.py)
- [lib/tests/streamlit/delta_generator_test.py](lib/tests/streamlit/delta_generator_test.py)
- [lib/tests/streamlit/elements/alert_test.py](lib/tests/streamlit/elements/alert_test.py)
- [lib/tests/streamlit/elements/heading_test.py](lib/tests/streamlit/elements/heading_test.py)
- [lib/tests/streamlit/elements/markdown_test.py](lib/tests/streamlit/elements/markdown_test.py)
- [lib/tests/streamlit/elements/progress_test.py](lib/tests/streamlit/elements/progress_test.py)
- [lib/tests/streamlit/git_util_test.py](lib/tests/streamlit/git_util_test.py)
- [lib/tests/streamlit/logger_test.py](lib/tests/streamlit/logger_test.py)
- [lib/tests/streamlit/runtime/caching/hashing_test.py](lib/tests/streamlit/runtime/caching/hashing_test.py)
- [lib/tests/streamlit/runtime/fragment_test.py](lib/tests/streamlit/runtime/fragment_test.py)
- [lib/tests/streamlit/runtime/pages_manager_test.py](lib/tests/streamlit/runtime/pages_manager_test.py)
- [lib/tests/streamlit/runtime/scriptrunner/script_runner_test.py](lib/tests/streamlit/runtime/scriptrunner/script_runner_test.py)
- [lib/tests/streamlit/runtime/scriptrunner_utils/script_requests_test.py](lib/tests/streamlit/runtime/scriptrunner_utils/script_requests_test.py)
- [lib/tests/streamlit/runtime/scriptrunner_utils/script_run_context_test.py](lib/tests/streamlit/runtime/scriptrunner_utils/script_run_context_test.py)
- [lib/tests/streamlit/runtime/state/session_state_test.py](lib/tests/streamlit/runtime/state/session_state_test.py)
- [lib/tests/streamlit/runtime/state/widgets_test.py](lib/tests/streamlit/runtime/state/widgets_test.py)
- [lib/tests/streamlit/source_util_test.py](lib/tests/streamlit/source_util_test.py)
- [lib/tests/streamlit/spinner_test.py](lib/tests/streamlit/spinner_test.py)
- [lib/tests/streamlit/streamlit_test.py](lib/tests/streamlit/streamlit_test.py)
- [lib/tests/streamlit/string_util_test.py](lib/tests/streamlit/string_util_test.py)
- [lib/tests/streamlit/type_util_test.py](lib/tests/streamlit/type_util_test.py)
- [lib/tests/streamlit/write_test.py](lib/tests/streamlit/write_test.py)
- [proto/streamlit/proto/BackMsg.proto](proto/streamlit/proto/BackMsg.proto)
- [proto/streamlit/proto/ForwardMsg.proto](proto/streamlit/proto/ForwardMsg.proto)
- [proto/streamlit/proto/GitInfo.proto](proto/streamlit/proto/GitInfo.proto)
- [proto/streamlit/proto/Progress.proto](proto/streamlit/proto/Progress.proto)

</details>





This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the Streamlit repository. It is intended to help onboarding engineers navigate the architectural layers from the Python backend to the React frontend.

## Core System Concepts

### Delta
A **Delta** is the fundamental unit of UI update in Streamlit. When a user calls a Streamlit command (e.g., `st.write`), the backend generates a `Delta` protocol buffer message containing the element's data and its position in the app layout [lib/streamlit/delta_generator.py:1]().

### DeltaGenerator (DG)
The `DeltaGenerator` is the primary internal class used to broadcast UI updates to the frontend. Every `st.*` command is a method on a `DeltaGenerator` instance. The "main" `DeltaGenerator` is what users interact with via the `st` namespace [lib/streamlit/__init__.py:91-102]().
Sources: [lib/streamlit/__init__.py:91-102](), [lib/streamlit/delta_generator.py:1](), [lib/tests/streamlit/delta_generator_test.py:95-119]()

### ScriptRunner
The `ScriptRunner` is a thread responsible for executing the user's Python script. It manages the lifecycle of a script run, handles reruns (triggered by file changes or widget interactions), and ensures that `Delta` messages are sent to the `AppSession` [lib/streamlit/runtime/scriptrunner/script_runner.py:1]().
Sources: [lib/streamlit/runtime/scriptrunner/script_runner.py:1]()

### AppSession
An `AppSession` represents a single browser tab connected to the Streamlit server. It coordinates between the `ScriptRunner` and the `WebsocketHandler`, maintaining the `SessionState` for that specific user.
Sources: [frontend/app/src/App.tsx:127]()

## Codebase Terminology

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ForwardMsg** | A Protobuf message sent from Backend to Frontend (contains Deltas, NewSession info, etc.). | [frontend/protobuf/ForwardMsg.proto:1]() |
| **BackMsg** | A Protobuf message sent from Frontend to Backend (contains widget updates, heartbeats). | [frontend/protobuf/BackMsg.proto:1]() |
| **Element** | A single UI component (e.g., a Slider, Header, or Chart). | [lib/streamlit/elements/write.py:1]() |
| **Block** | A container element that can hold other elements (e.g., `st.columns`, `st.tabs`). | [lib/streamlit/delta_generator.py:115]() |
| **Widget** | An interactive element that can send state back to the Python script. | [lib/streamlit/runtime/state/session_state.py:157]() |
| **Fragment** | A decorated function (`@st.fragment`) that can rerun independently of the full script. | [lib/streamlit/__init__.py:134]() |
| **WStates** | A mapping of widget IDs to their values, which can be serialized or deserialized. | [lib/streamlit/runtime/state/session_state.py:157-162]() |

Sources: [lib/streamlit/__init__.py:134](), [lib/streamlit/elements/write.py:1](), [lib/streamlit/delta_generator.py:115](), [lib/streamlit/runtime/state/session_state.py:157-162]()

## System Architecture Mapping

The following diagram bridges the gap between high-level concepts and the specific code entities that implement them.

### Data Flow: From Python Command to React Component
"This diagram tracks the lifecycle of an `st.markdown` call through the system."

```mermaid
graph TD
    subgraph "Python Space (Backend)"
        A["st.markdown()"] -- "calls" --> B["DeltaGenerator.markdown()"]
        B -- "creates" --> C["Delta Protobuf"]
        C -- "wrapped in" --> D["ForwardMsg"]
        D -- "sent via" --> E["AppSession / WebSocket"]
    end

    subgraph "TypeScript Space (Frontend)"
        E -- "received by" --> F["ConnectionManager.tsx"]
        F -- "dispatches to" --> G["App.tsx"]
        G -- "renders" --> H["Markdown.tsx"]
    end
```
Sources: [lib/streamlit/elements/markdown.py:1](), [lib/streamlit/delta_generator.py:1](), [frontend/app/src/App.tsx:1](), [frontend/app/src/App.test.tsx:38]()

## Frontend Workspace Structure
Streamlit uses a Yarn workspace monorepo for its frontend assets [frontend/package.json:5-15]().

*   **@streamlit/app**: The main React application entry point [frontend/app/package.json:2]().
*   **@streamlit/lib**: The core library of UI components and theme utilities [frontend/lib/package.json:2]().
*   **@streamlit/protobuf**: Generated TypeScript classes from `.proto` files [frontend/protobuf/package.json:2]().
*   **@streamlit/connection**: Logic for managing WebSockets and the server connection [frontend/connection/package.json:2]().

### Frontend Entity Mapping
"This diagram maps logical frontend responsibilities to their package locations."

```mermaid
graph LR
    subgraph "frontend/app"
        APP["App.tsx (Root Component)"]
    end

    subgraph "frontend/lib"
        COMP["BaseUI / Theme Utils"]
        WIDG["Widget Implementations"]
    end

    subgraph "frontend/protobuf"
        PROTO["proto.js (Generated Types)"]
    end

    APP -- "imports components" --> COMP
    APP -- "uses state types" --> PROTO
    WIDG -- "styled by" --> COMP
```
Sources: [frontend/app/src/App.tsx:23](), [frontend/lib/src/index.ts:1](), [frontend/protobuf/proto.js:1](), [frontend/connection/src/ConnectionManager.ts:1]()

## Configuration System
Streamlit uses a hierarchical configuration system. Options can be set via:
1.  **Global/Project TOML**: `~/.streamlit/config.toml` or `./.streamlit/config.toml`.
2.  **Environment Variables**: Prefixed with `STREAMLIT_` (e.g., `STREAMLIT_SERVER_PORT`).
3.  **CLI Flags**: (e.g., `--server.port 8501`).
4.  **In-script API**: `st.set_option` (limited to specific scriptable options) [lib/streamlit/__init__.py:330]().

The `ConfigOption` class defines the metadata for each setting.
Sources: [lib/streamlit/__init__.py:330]()

## Build & Development Jargon

*   **Protobuf Generation**: The process of compiling `.proto` files into Python (`_pb2.py`) and TypeScript (`proto.js`) files. Handled via `make protobuf` [Makefile:106-135]().
*   **Editable Install**: Running `pip install -e lib` (or via `uv sync`) so that changes to the Streamlit source code are immediately reflected without re-installation [Makefile:147-170]().
*   **Agg Backend**: A non-interactive Matplotlib backend used by Streamlit to prevent crashes when rendering charts in background threads [lib/streamlit/__init__.py:50-57]().
*   **Custom Components (v1 vs v2)**: 
    *   **v1**: Iframe-based components using `declare_component`.
    *   **v2 (Bidi)**: Newer bidirectional components that allow deeper integration with Streamlit's state [lib/streamlit/delta_generator.py:43]().

Sources: [Makefile:106-135](), [Makefile:147-170](), [lib/streamlit/__init__.py:50-57](), [lib/streamlit/delta_generator.py:43]()