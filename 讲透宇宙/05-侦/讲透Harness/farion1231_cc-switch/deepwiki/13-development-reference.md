<!-- source: DeepWiki mcp.deepwiki.com · repo farion1231/cc-switch · page 13 Development Reference · fetched 2026-11-13 -->

# Development Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/commands/mcp.rs](src-tauri/src/commands/mcp.rs)
- [src-tauri/src/commands/mod.rs](src-tauri/src/commands/mod.rs)
- [src-tauri/src/commands/omp.rs](src-tauri/src/commands/omp.rs)
- [src-tauri/src/commands/openclaw.rs](src-tauri/src/commands/openclaw.rs)
- [src-tauri/src/commands/pi.rs](src-tauri/src/commands/pi.rs)
- [src-tauri/src/commands/profile.rs](src-tauri/src/commands/profile.rs)
- [src-tauri/src/settings.rs](src-tauri/src/settings.rs)
- [src/i18n/locales/en.json](src/i18n/locales/en.json)
- [src/i18n/locales/ja.json](src/i18n/locales/ja.json)
- [src/i18n/locales/zh-TW.json](src/i18n/locales/zh-TW.json)
- [src/i18n/locales/zh.json](src/i18n/locales/zh.json)
- [src/types.ts](src/types.ts)

</details>



This page provides a technical reference and high-level architecture guide for developers working on the CC Switch codebase. It covers frontend and backend layers, IPC commands, type definitions, configuration utilities, and testing infrastructure, linking to dedicated child pages for deep technical details.

## Child Pages

For specific implementation details, see the following child pages:
- [Frontend Architecture](#13.1) — Explain React component structure, TanStack Query usage, custom hooks, shadcn/Tailwind UI primitives, sidebar/shell navigation, and the AppSwitcher model
- [Backend Architecture](#13.2) — Detail the Rust backend structure: services layer, command handlers, database DAOs, error handling, and the store/state pattern
- [IPC Commands Reference](#13.3) — Comprehensive list of Tauri commands with parameters, return types, and usage examples
- [Type Definitions](#13.4) — Document key TypeScript and Rust type definitions: Provider, McpServer, Settings, UniversalProvider, proxy/usage/subscription types
- [Configuration Utilities](#13.5) — Reference for configuration utility functions: JSON/TOML parsing, deep merge/clone, format conversion, template substitution, and validation
- [Testing Infrastructure](#13.6) — Document the test setup: Vitest unit tests, MSW mock service worker and Tauri mocks, Rust integration/golden tests, and test patterns

---

## 13.1. Frontend Architecture & Component Structure

The frontend is built using React and TypeScript, leveraging TanStack Query for server state management and custom hooks for client-side business logic encapsulation. UI components are styled using Tailwind CSS and structured around a sidebar/shell layout with an `AppSwitcher` model.

For details, see [Frontend Architecture](#13.1).

### Frontend Component to Code Entity Bridge

```mermaid
graph TB
    subgraph "Natural Language Space"
        UI[""UI Component Layer""]
        Hooks[""Custom Hook Layer""]
        API[""API Invocation Layer""]
    end

    subgraph "Code Entity Space"
        AppSwitcher[""src/components/AppSwitcher.tsx""]
        UseProvider[""src/hooks/useProviderActions.ts""]
        ApiModule[""src/lib/api.ts""]
    end

    UI -->|"renders"| AppSwitcher
    Hooks -->|"encapsulates"| UseProvider
    API -->|"calls invoke"| ApiModule

    style UI fill:none
    style Hooks fill:none
    style API fill:none
    style AppSwitcher fill:none
    style UseProvider fill:none
    style ApiModule fill:none
```
Sources: [src/types.ts:1-218]()

---

## 13.2. Backend Architecture & Service Layer

The Rust backend follows a layered architecture where Tauri command handlers (`src-tauri/src/commands/mod.rs`) delegate business logic to services before persisting state via SQLite data access objects. State sharing is managed through the Tauri app store and mutex-protected database connections.

For details, see [Backend Architecture](#13.2).

### Backend Service to Code Entity Bridge

```mermaid
graph TB
    subgraph "Natural Language Space"
        Cmd[""Command Handlers""]
        Srv[""Business Services""]
        DAO[""Data Access / SQLite""]
    end

    subgraph "Code Entity Space"
        CmdMod[""src-tauri/src/commands/provider.rs""]
        ProvSrv[""src-tauri/src/services/provider.rs""]
        SqlHelpers[""src-tauri/src/services/sql_helpers.rs""]
    end

    Cmd -->|"dispatches"| CmdMod
    Srv -->|"implements logic"| ProvSrv
    DAO -->|"queries DB"| SqlHelpers

    style Cmd fill:none
    style Srv fill:none
    style DAO fill:none
    style CmdMod fill:none
    style ProvSrv fill:none
    style SqlHelpers fill:none
```
Sources: [src-tauri/src/commands/mod.rs:1-111]()

---

## 13.3. IPC Commands Reference

Tauri commands bridge the React frontend and Rust backend, facilitating asynchronous operations such as provider CRUD actions, proxy lifecycle management, MCP server synchronization, and profile switching.

For details, see [IPC Commands Reference](#13.3).

Sources: [src-tauri/src/commands/mod.rs:1-111](), [src-tauri/src/commands/mcp.rs:1-40]()

---

## 13.4. Type Definitions

Data exchange across the Tauri IPC boundary relies on strongly-typed interfaces in TypeScript (`src/types.ts`) mapped directly to Serde-serializable Rust structs.

For details, see [Type Definitions](#13.4).

Sources: [src/types.ts:1-218](), [src-tauri/src/settings.rs:1-107]()

---

## 13.5. Configuration Utilities

Configuration utilities handle file parsing (JSON, TOML, dotenv), deep merging of configurations, format conversions, and template value substitution for managed AI CLI applications.

For details, see [Configuration Utilities](#13.5).

Sources: [src-tauri/src/commands/profile.rs:1-60]()

---

## 13.6. Testing Infrastructure

The testing setup integrates Vitest and MSW (Mock Service Worker) for frontend unit and hook testing, alongside Cargo test suites and environment isolation (`CC_SWITCH_TEST_HOME`) for Rust backend integration and golden tests.

For details, see [Testing Infrastructure](#13.6).

Sources: [src-tauri/src/commands/omp.rs:33-73]()

---

