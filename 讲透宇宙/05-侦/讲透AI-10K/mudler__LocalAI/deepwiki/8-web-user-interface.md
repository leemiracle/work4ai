<!-- source: DeepWiki mcp.deepwiki.com · repo mudler/LocalAI · page 8 Web User Interface · fetched 2026-11-19 -->

# Web User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/http/react-ui/bun.lock](core/http/react-ui/bun.lock)
- [core/http/react-ui/coverage-baseline.txt](core/http/react-ui/coverage-baseline.txt)
- [core/http/react-ui/e2e/coverage-fixtures.js](core/http/react-ui/e2e/coverage-fixtures.js)
- [core/http/react-ui/e2e/v8-coverage.js](core/http/react-ui/e2e/v8-coverage.js)
- [core/http/react-ui/package-lock.json](core/http/react-ui/package-lock.json)
- [core/http/react-ui/package.json](core/http/react-ui/package.json)
- [core/http/react-ui/src/components/NodeInstallPicker.jsx](core/http/react-ui/src/components/NodeInstallPicker.jsx)
- [core/http/react-ui/src/components/share/shareClients.js](core/http/react-ui/src/components/share/shareClients.js)
- [core/http/react-ui/src/pages/Backends.jsx](core/http/react-ui/src/pages/Backends.jsx)
- [core/http/react-ui/src/utils/api.js](core/http/react-ui/src/utils/api.js)
- [core/http/react-ui/src/utils/config.js](core/http/react-ui/src/utils/config.js)
- [core/http/react-ui/src/utils/nodeInstallSummary.js](core/http/react-ui/src/utils/nodeInstallSummary.js)
- [core/http/react-ui/src/utils/pageSharesApi.js](core/http/react-ui/src/utils/pageSharesApi.js)
- [core/http/react-ui/tests/unit/nodeinstallsummary.test.mjs](core/http/react-ui/tests/unit/nodeinstallsummary.test.mjs)
- [core/http/react-ui/tests/unit/pageshares.test.mjs](core/http/react-ui/tests/unit/pageshares.test.mjs)
- [core/http/react-ui/vite.config.js](core/http/react-ui/vite.config.js)
- [core/http/routes/localai.go](core/http/routes/localai.go)
- [core/http/routes/ui_api.go](core/http/routes/ui_api.go)
- [scripts/ui-coverage-check.sh](scripts/ui-coverage-check.sh)

</details>



The LocalAI Web User Interface provides a browser-based environment for interacting with local AI models, studio features, agents, and add-ons [core/http/react-ui/package.json:1-75](). It consists of a modern React-based Single Page Application (SPA) located under `core/http/react-ui` that communicates with backend services via REST endpoints and Server-Sent Events (SSE) [core/http/react-ui/src/utils/api.js:54-60]().

For detailed information on specific subsystems, refer to the child pages:
- [Chat Interface](#8.1)
- [Model Management UI](#8.2)
- [Backend Management UI](#8.3)
- [Agent and Settings UI](#8.4)
- [Add-ons UI and Host SDK](#8.5)
- [Localization and Workspace Files UI](#8.6)

---

## Architecture Overview

The web client is built using Vite [core/http/react-ui/package.json:57]() and served directly by the core Go binary via the Echo web framework (`core/http/routes/ui_api.go`) [core/http/routes/ui_api.go:130-131](). The UI interacts with structured API groups such as `modelsApi` [core/http/react-ui/src/utils/api.js:71-151]() and operations cache (`galleryop.OpCache`) [core/http/routes/ui_api.go:142-143]() to coordinate background tasks, model galleries, and add-on states.

Title: "UI Client to Core Server Architecture"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace [User & Client Actions]"
        BrowseCatalog[""Browse Model/Backend Catalog""]
        InstallAction[""Install or Configure Model""]
    end

    subgraph "CodeEntitySpace [React and Go Routing]"
        ReactClient[""modelsApi (src/utils/api.js)""]
        EchoRouter[""RegisterUIAPIRoutes (core/http/routes/ui_api.go)""]
        OpCache[""OpCache.GetStatus() (galleryop)""]
    end

    BrowseCatalog -->|"Invokes fetch"| ReactClient
    InstallAction -->|"POST /api/models/install"| EchoRouter
    ReactClient -->|"HTTP GET /api/operations"| EchoRouter
    EchoRouter -->|"Queries job status"| OpCache
```

Sources:
- [core/http/routes/ui_api.go:130-153]()
- [core/http/react-ui/src/utils/api.js:71-125]()
- [core/http/react-ui/src/utils/config.js:1-44]()

---

## Shared UI Kit and Design System

The React UI enforces consistency through a centralized library of primitives under `core/http/react-ui/src/components/ui/` [core/http/react-ui/package.json:1-75](). Components rely on custom CSS design tokens defined in `theme.css`. Automated code quality gates (`scripts/ui-kit-gate.mjs`) and unit tests (`tests/unit/uikitgate.test.mjs`) actively prevent design regression or the introduction of unapproved raw DOM elements [core/http/react-ui/package.json:17-18]().

Title: "UI Component and Quality Gate Enforcement"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace [Design and Compliance]"
        DesignSystem[""Unified UI Kit Primitives""]
        QualityGate[""Automated Style & Component Ratchet""]
    end

    subgraph "CodeEntitySpace [React Components & Gates]"
        UIComponents[""src/components/ui/ (Button, Switch, SideSheet)""]
        GateScript[""ui-kit-gate.mjs (scripts/)""]
        UnitTests[""uikitgate.test.mjs (tests/unit/)""]
    end

    DesignSystem -->|"Implements"| UIComponents
    QualityGate -->|"Executes check"| GateScript
    UnitTests -->|"Validates source files against"| GateScript
```

Sources:
- [core/http/react-ui/package.json:17-20]()
- [core/http/react-ui/src/pages/Backends.jsx:1-38]()

---

## Add-on Host SDK and Client Integration

Add-on views integrate into the main application shell utilizing the host SDK (`hostComponents`, `hostServices`) [core/http/react-ui/package.json:22-23](). The client-side architecture supports modular resource management, sharing dialog transports (such as `pageShareClient` and `folderShareClient`), and asynchronous error handling via uniform response wrappers [core/http/react-ui/src/utils/api.js:13-40](), [core/http/react-ui/src/components/share/shareClients.js:1-58]().

Sources:
- [core/http/react-ui/src/utils/api.js:1-40]()
- [core/http/react-ui/src/components/share/shareClients.js:1-58]()
- [core/http/react-ui/src/utils/pageSharesApi.js:1-104]()

---

## Child Pages Reference

For deep-dive documentation into each specific segment of the Web UI, please consult the child pages:

- **[Chat Interface](#8.1)** — `Chat.jsx` and `Home.jsx`, server-backed chat sessions, SSE streaming with retry/resume logic, reasoning effort sliders, media history, and advanced composer behaviors.
- **[Model Management UI](#8.2)** — Gallery catalog browsing, asynchronous model installation progress tracking, interactive configuration editors, and catalog view localization.
- **[Backend Management UI](#8.3)** — Backend discovery, external backend registration, node install pickers, and live installation monitoring dashboards.
- **[Agent and Settings UI](#8.4)** — Agent creation wizards, presets and abilities, system settings schemas, P2P cluster node management, and WebRTC-based Talk voice interfaces.
- **[Add-ons UI and Host SDK](#8.5)** — Component views (`BrowseView`, `AppsView`, `AddonRow`), add-on state machines, upgrade/approval workflows, and host SDK services.
- **[Localization and Workspace Files UI](#8.6)** — Locale namespaces in `public/locales`, i18n conventions, add-on dictionaries, translation lint tooling (`i18ncheck`), and workspace file browsers.

Sources:
- [core/http/react-ui/package.json:1-75]()
- [core/http/react-ui/src/utils/api.js:1-151]()

---

