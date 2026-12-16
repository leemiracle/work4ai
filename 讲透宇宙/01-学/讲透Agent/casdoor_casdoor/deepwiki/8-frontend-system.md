<!-- source: DeepWiki mcp.deepwiki.com · repo casdoor/casdoor · page 8 Frontend System · fetched 2026-11-13 -->

# Frontend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/package.json](web/package.json)
- [web/src/index.css](web/src/index.css)
- [web/src/locales/de/data.json](web/src/locales/de/data.json)
- [web/src/locales/en/data.json](web/src/locales/en/data.json)
- [web/src/locales/es/data.json](web/src/locales/es/data.json)
- [web/src/locales/fr/data.json](web/src/locales/fr/data.json)
- [web/src/locales/ja/data.json](web/src/locales/ja/data.json)
- [web/src/locales/pt/data.json](web/src/locales/pt/data.json)
- [web/src/locales/tr/data.json](web/src/locales/tr/data.json)
- [web/src/locales/vi/data.json](web/src/locales/vi/data.json)
- [web/src/locales/zh/data.json](web/src/locales/zh/data.json)
- [web/yarn.lock](web/yarn.lock)

</details>



The Frontend System is a comprehensive React-based single-page application (SPA) that serves as the primary interface for Casdoor. It is architected to handle two distinct use cases: end-user authentication flows (login, signup, MFA) and an administrative management dashboard for identity, access control, and system configuration.

This page provides a high-level overview of the frontend architecture and core services. Detailed technical documentation is available in the following child pages:
- **[UI Components](#8.1)** — Covers routing, the data-driven form engine, management pages, and the AI chat interface.
- **[Internationalization](#8.2)** — Details the i18next configuration and support for 20+ languages.
- **[Build System and Theming](#8.3)** — Explains the build pipeline (Vite for the new frontend, craco/webpack for `web-old/`) and the dynamic theming system (Radix UI/Tailwind CSS for `web/`, Ant Design for `web-old/`).

## System Architecture

The current frontend (`web/`) is a TypeScript/React/Vite application. It leverages Radix UI for accessible components and Tailwind CSS for styling. The legacy frontend (`web-old/`) is a JavaScript/React/CRA application using Ant Design. This page focuses on the `web/` frontend.

### Core Component Hierarchy

The following diagram maps the logical frontend structure to specific code entities within the `web/src` directory.

```mermaid
graph TD
    subgraph "React Application Root [web/src/main.tsx]"
        App["App Component<br/>(web/src/App.tsx)"]
        I18nextProvider["i18next Provider<br/>(Internationalization)"]
        BrowserRouter["React Router<br/>(BrowserRouter)"]
    end

    subgraph "Entry Pages (Public/Auth) [web/src/routes/]"
        LoginPage["LoginPage<br/>(web/src/routes/LoginPage.tsx)"]
        SignupPage["SignupPage<br/>(web/src/routes/SignupPage.tsx)"]
        ForgetPage["ForgetPage<br/>(web/src/routes/ForgetPage.tsx)"]
    end

    subgraph "Management Interface (Protected) [web/src/routes/]"
        Dashboard["Dashboard<br/>(web/src/routes/DashboardPage.tsx)"]
        ManagementPage["ManagementPage<br/>(web/src/routes/ManagementPage.tsx)"]
    end

    App --> I18nextProvider
    I18nextProvider --> BrowserRouter
    BrowserRouter --> EntryPage["EntryPage"]
    BrowserRouter --> ManagementPage
    
    EntryPage --> LoginPage
    EntryPage --> SignupPage
    EntryPage --> ForgetPage
    
    ManagementPage --> Dashboard
```
Sources: [web/package.json:59-63](), [web/src/locales/zh/data.json:1-7](), [web/src/locales/en/data.json:1-7](), [web/src/locales/de/data.json:1-7](), [web/src/locales/ja/data.json:1-7](), [web/src/locales/fr/data.json:1-7](), [web/src/locales/es/data.json:1-7](), [web/src/locales/vi/data.json:1-7](), [web/src/locales/pt/data.json:1-7]()

### Navigation and Routing Logic

The application uses `react-router-dom` to manage navigation. The `ManagementPage` component dynamically renders the sidebar and top navigation based on the user's permissions and the organization's configuration.

| Route Pattern | Component | Purpose |
|:---|:---|:---|
| `/login`, `/signup` | `LoginPage`, `SignupPage` | Public-facing authentication and registration. |
| `/forget` | `ForgetPage` | Password recovery and reset flow. |
| `/callback` | `AuthCallback` | Handles OAuth2/OIDC provider redirects. |
| `/`, `/users`, `/apps` | `ManagementPage` | Administrative dashboard and resource management. |

Sources: [web/package.json:63]()

## Global State and Authentication

Authentication state is managed globally and updated via API calls to the backend to retrieve the current session's `account` object.

### Authentication Lifecycle

The frontend relies on `AuthBackend` and `Setting` utilities to communicate with the Golang API.

```mermaid
sequenceDiagram
    participant Browser
    participant App as "App.tsx"
    participant AuthB as "AuthBackend.ts"
    participant Setting as "Setting.ts"

    Browser->>App: Initial Load
    App->>Setting: initServerUrl()
    App->>App: useEffect (on mount)
    App->>App: getAccount()
    App->>AuthB: getAccount()
    AuthB-->>App: {status: "ok", data: account}
    App->>App: setState({account: data})
    
    Note over App: Check MFA Requirements
    alt MFA Required (Setting.isRequiredEnableMfa)
        App->>Browser: navigate("/mfa/setup")
    else Authenticated
        App->>App: Render ManagementPage
    end
```
Sources: []()

## Theming and Localization

Casdoor supports dynamic branding where the UI adapts to the `ThemeData` of the specific Application or Organization being accessed.

- **Theming**: The `web/` frontend uses Tailwind CSS and Radix UI. Theming is primarily handled via CSS variables defined in [web/src/index.css:10-66]() for light mode and [web/src/index.css:72-126]() for dark mode. These variables control colors, borders, and other visual aspects. For details, see [Build System and Theming](#8.3).
- **Localization**: Support for 20+ languages is managed via `i18next`. The `web/src/locales/` directory contains JSON files for different languages, such as [web/src/locales/en/data.json]() and [web/src/locales/zh/data.json](). For details, see [Internationalization](#8.2).

| Feature | Code Entity | File |
|:---|:---|:---|
| CSS Variables (Light) | `--background`, `--primary`, etc. | [web/src/index.css:10-66]() |
| CSS Variables (Dark) | `--background`, `--primary`, etc. | [web/src/index.css:72-126]() |
| i18n Configuration | `i18next` | [web/package.json:55]() |
| English Locale Data | JSON keys | [web/src/locales/en/data.json:1-117]() |
| Chinese Locale Data | JSON keys | [web/src/locales/zh/data.json:1-170]() |

Sources: [web/src/index.css:10-66](), [web/src/index.css:72-126](), [web/package.json:55](), [web/src/locales/en/data.json:1-117](), [web/src/locales/zh/data.json:1-170]()

## Integration Features

### AI Assistant
The frontend integrates an AI assistant. The default endpoint is configured via `AiAssistantUrl`.

### Multi-Tenant Navigation
The sidebar in the management interface is dynamic. It reads `navItems` from the `Organization` object (or `userNavItems` for non-admins).

### Data-Driven Forms
Signup and login pages are partially driven by configuration. For example, the `SignupPage` renders form items based on the application's `signupItems` configuration, supporting various input types.

---

