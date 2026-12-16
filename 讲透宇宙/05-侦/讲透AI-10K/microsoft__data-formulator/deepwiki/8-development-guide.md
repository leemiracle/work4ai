<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/data-formulator · page 8 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/dev-guides-first.mdc](.cursor/rules/dev-guides-first.mdc)
- [.cursor/rules/i18n-no-hardcoded-strings.mdc](.cursor/rules/i18n-no-hardcoded-strings.mdc)
- [.cursor/skills/error-handling/SKILL.md](.cursor/skills/error-handling/SKILL.md)
- [.cursor/skills/language-injection/SKILL.md](.cursor/skills/language-injection/SKILL.md)
- [CODESPACES.md](CODESPACES.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [README.md](README.md)
- [package.json](package.json)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)
- [yarn.lock](yarn.lock)

</details>



This guide provides technical information for developers who want to contribute to Data Formulator, extend its functionality, or understand its internal architecture. It covers development environment setup, code organization, development workflows, and extension patterns.

For installation and configuration instructions for end users, see [Installation](#2.1) and [Configuration](#2.3). For API documentation, see [Frontend Utilities](#9.1) and [Backend HTTP Routes](#9.2).

---

## Development Environment Overview

Data Formulator is a full-stack application with a React frontend and a Flask backend. Development typically involves running a Vite dev server alongside the Python backend.

```mermaid
graph TB
    subgraph "Development Machine"
        subgraph "Frontend Environment [Yarn + Vite]"
            ViteDev["Vite Dev Server<br/>'yarn start'<br/>Port 5173"]
            SourceTS["TypeScript Source<br/>src/"]
            Vitest["Vitest<br/>'yarn test'"]
        end
        
        subgraph "Backend Environment [uv + Flask]"
            FlaskDev["Flask Server<br/>'uv run data_formulator --dev'<br/>Port 5567"]
            PythonSrc["Python Source<br/>py-src/data_formulator/"]
            Pytest["Pytest<br/>'uv run pytest'"]
        end
    end
    
    subgraph "Browser"
        ReactApp["React UI<br/>http://localhost:5173"]
    end
    
    SourceTS --> ViteDev
    ViteDev --> ReactApp
    ReactApp --> FlaskDev
    FlaskDev --> PythonSrc
```

**Sources:** [DEVELOPMENT.md:10-80](), [package.json:89-95](), [pyproject.toml:102-110]()

---

## Technology Stack and Dependencies

The project uses a modern JavaScript/TypeScript stack for the frontend and Python for the backend.

### Frontend Dependencies

| Category | Key Packages | Purpose |
|----------|--------------|---------|
| **Framework** | `react`, `react-dom` | Core UI framework |
| **State Management** | `@reduxjs/toolkit`, `react-redux`, `redux-persist` | Centralized state with persistence |
| **UI Library** | `@mui/material`, `@mui/icons-material` | Material Design components |
| **Visualization** | `vega`, `vega-lite`, `flint-chart` | Declarative charts and Flint engine |
| **Rich Text** | `@tiptap/core`, `react-markdown` | Report editing and rendering |
| **Build Tool** | `vite`, `vitest` | Fast development and testing |

**Sources:** [package.json:17-88](), [package.json:108-135]()

### Backend Dependencies

| Category | Key Packages | Purpose |
|----------|--------------|---------|
| **Web Server** | `flask`, `flask-cors` | Web server framework |
| **Data Engine** | `duckdb`, `pandas`, `pyarrow` | SQL engine and data manipulation |
| **AI Integration** | `litellm`, `openai` | Unified LLM interface |
| **Security** | `PyJWT`, `azure-identity` | Auth and identity management |
| **Sandbox** | `playwright` (optional) | Headless browser for data loading |

**Sources:** [pyproject.toml:23-78]()

---

## Project Structure and Code Organization

The codebase is split between `src/` (TypeScript frontend) and `py-src/` (Python backend).

```mermaid
graph LR
    subgraph "Repository Root"
        direction TB
        Frontend["src/<br/>React Components & Redux"]
        Backend["py-src/data_formulator/<br/>Flask Routes & AI Agents"]
        Sandbox["py-src/data_formulator/sandbox/<br/>Code Execution"]
        Docs["docs/dev-guides/<br/>Technical Specs"]
    end

    subgraph "Key Code Entities"
        AnalystAgent["AnalystAgent<br/>agents/analyst_agent.py"]
        DFSlice["dfSlice<br/>store/dfSlice.ts"]
        DBManager["DBManagerPane<br/>components/DBManagerPane.tsx"]
        ExternalLoader["ExternalDataLoader<br/>data_loader/external_data_loader.py"]
    end
```

**Sources:** [pyproject.toml:85-91](), [DEVELOPMENT.md:203](), [.cursor/rules/dev-guides-first.mdc:11-30]()

---

## Development Workflow

### Local Setup and Execution
The project recommends using `uv` for Python dependency management. Developers typically run the backend in `--dev` mode to serve API requests while the frontend runs via Vite for hot-reloading.

For detailed setup instructions, see [Local Development Setup](#8.1).

### Build and Deployment
Production builds involve bundling the frontend into the Python package's `dist` folder and then creating a Python wheel. Desktop versions are packaged using PyInstaller.

For build steps and CI/CD details, see [Building and Deployment](#8.2).

### Frontend Conventions
The frontend strictly follows an i18n-first approach (no hardcoded strings) and uses Redux Toolkit for all state management.

For UI patterns and i18n rules, see [Frontend Development](#8.3).

**Sources:** [DEVELOPMENT.md:99-140](), [.cursor/rules/i18n-no-hardcoded-strings.mdc:1-9]()

---

## Extension Points

### Data Connectors
Data Formulator can be extended to support new databases or APIs by implementing the `ExternalDataLoader` interface. This allows the system to browse catalogs and fetch data into the session DuckDB.

For a tutorial on adding loaders, see [Adding External Data Loaders](#8.4).

### AI Agents and Skills
The system uses a unified `AnalystAgent` framework. Developers can add new capabilities by defining "Skills"—combinations of a `SKILL.md` prompt, `tools.json` definitions, and Python implementations.

For instructions on creating new agent skills, see [Adding New AI Agents and Skills](#8.5).

**Sources:** [pyproject.toml:98-100](), [.cursor/rules/dev-guides-first.mdc:18-26]()

---

## Core Development Principles

1.  **Safety First**: AI-generated code must run in a sandbox. The default `local` sandbox uses audit hooks, while the `docker` sandbox provides full container isolation. [DEVELOPMENT.md:180-195]()
2.  **Unified Protocol**: All AI agents and data loaders follow the NDJSON streaming protocol for real-time UI updates. [.cursor/skills/error-handling/SKILL.md:33-49]()
3.  **Language Neutrality**: Prompts are dynamically injected with language instructions based on the user's UI settings to ensure multi-lingual support. [.cursor/skills/language-injection/SKILL.md:13-25]()
4.  **Documentation Sync**: Any change to cross-cutting conventions must be reflected in the `docs/dev-guides/` directory. [.cursor/rules/dev-guides-first.mdc:33-56]()

**Sources:** [DEVELOPMENT.md:180-203](), [.cursor/rules/dev-guides-first.mdc:1-70]()

---

