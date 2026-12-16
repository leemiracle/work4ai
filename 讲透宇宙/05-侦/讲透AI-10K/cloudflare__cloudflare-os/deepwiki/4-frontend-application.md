<!-- source: DeepWiki mcp.deepwiki.com · repo cloudflare/cloudflare-os · page 4 Frontend Application · fetched 2026-11-19 -->

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/workshop-frontend/index.html](packages/workshop-frontend/index.html)
- [packages/workshop-frontend/public/icons/app-192.png](packages/workshop-frontend/public/icons/app-192.png)
- [packages/workshop-frontend/public/icons/app-512.png](packages/workshop-frontend/public/icons/app-512.png)
- [packages/workshop-frontend/public/icons/app-maskable-512.png](packages/workshop-frontend/public/icons/app-maskable-512.png)
- [packages/workshop-frontend/public/icons/apple-touch-icon.png](packages/workshop-frontend/public/icons/apple-touch-icon.png)
- [packages/workshop-frontend/public/manifest.webmanifest](packages/workshop-frontend/public/manifest.webmanifest)
- [packages/workshop-frontend/src/App.tsx](packages/workshop-frontend/src/App.tsx)
- [packages/workshop-frontend/src/LoginPage.tsx](packages/workshop-frontend/src/LoginPage.tsx)
- [packages/workshop-frontend/src/ServerConfigContext.tsx](packages/workshop-frontend/src/ServerConfigContext.tsx)
- [packages/workshop-frontend/src/SignupPage.tsx](packages/workshop-frontend/src/SignupPage.tsx)
- [packages/workshop-frontend/src/components/AppShell/Sidebar.tsx](packages/workshop-frontend/src/components/AppShell/Sidebar.tsx)
- [packages/workshop-frontend/src/components/BlueprintList.tsx](packages/workshop-frontend/src/components/BlueprintList.tsx)
- [packages/workshop-frontend/src/components/Header.tsx](packages/workshop-frontend/src/components/Header.tsx)
- [packages/workshop-frontend/src/main.tsx](packages/workshop-frontend/src/main.tsx)
- [packages/workshop-frontend/src/routes/blueprints.tsx](packages/workshop-frontend/src/routes/blueprints.tsx)
- [packages/workshop-frontend/src/routes/context.tsx](packages/workshop-frontend/src/routes/context.tsx)
- [packages/workshop-frontend/src/routes/workspaces.tsx](packages/workshop-frontend/src/routes/workspaces.tsx)

</details>



The `workshop-frontend` is a Single Page Application (SPA) built with **React** and **TanStack Router** [packages/workshop-frontend/src/main.tsx:1-9](). It serves as the primary interface for Cloudflare OS, providing a unified shell for workspace collaboration, AI agent interaction, and capability management via Gatekeepers.

The frontend communicates with the backend kernel primarily through a long-lived **WebSocket RPC** connection using the `capnweb` library [packages/workshop-frontend/src/main.tsx:4-90]().

## Connection Lifecycle & RPC

The application establishes a persistent WebSocket connection to the backend immediately upon initialization [packages/workshop-frontend/src/main.tsx:86-93](). This connection carries all RPC traffic between the client and the Durable Objects in the kernel.

*   **Session Management**: Connections are managed as global state to prevent React's development-mode double-mounting from creating redundant WebSockets [packages/workshop-frontend/src/main.tsx:58-75]().
*   **Automatic Reconnection**: The system implements a jittered exponential backoff strategy and probe timeouts for broken connections [packages/workshop-frontend/src/main.tsx:99-128]().
*   **Public API**: The initial connection targets a `PublicApi` stub, which allows for unauthenticated actions like `login` and `createAccount` [packages/workshop-frontend/src/main.tsx:22-46]().
*   **Contextual RPC**: Once authenticated, contextual stubs are provided for all user-scoped operations [packages/workshop-frontend/src/main.tsx:5-9]()

Title: "WebSocket RPC Connection and Routing Architecture"
```mermaid
graph TD
    subgraph "Browser [workshop-frontend]"
        Main["main.tsx"]
        RpcCtx["RpcContext.tsx"]
        AuthCtx["AuthContext.tsx"]
        Router["router.ts"]
    end

    subgraph "Backend [workshop-backend]"
        RouterWorker["Router Worker"]
        UserDO["UserDurableObject"]
        OverseerDO["OverseerDurableObject"]
    end

    Main -->|"newWebSocketRpcSession()"| RouterWorker
    RpcCtx -->|"provides PublicApi stub"| Router
    AuthCtx -->|"upgrades to AuthenticatedApi"| UserDO
    RouterWorker -->|"routes by Auth Token"| UserDO
    UserDO -->|"proxies to"| OverseerDO
```
Sources: [packages/workshop-frontend/src/main.tsx:58-145](), [packages/workshop-frontend/src/main.tsx:5-9]()

## Authentication Flow

Authentication is handled via a combination of local credentials (password-based) and OAuth-mediated Gatekeeper logins.

1.  **Login Initialization**: The `LoginPage` queries the server for `ServerConfig` to determine which authentication methods (Password vs. OAuth Vendors) are enabled [packages/workshop-frontend/src/LoginPage.tsx:25-86]().
2.  **Credential Submission**: For password auth, the frontend hashes the password client-side using Argon2id (via `hashPassword`) before transmission [packages/workshop-frontend/src/LoginPage.tsx:38-39]().
3.  **Token Persistence**: Upon successful login, an `authToken` is stored in `localStorage` [packages/workshop-frontend/src/LoginPage.tsx:41-43](). Account creation is similarly handled via `SignupPage` [packages/workshop-frontend/src/SignupPage.tsx:61-86]().
4.  **Dev Auto-Login**: In development environments, the system can bypass the login screen by automatically creating/signing into a configured development account [packages/workshop-frontend/src/main.tsx:22-46]().

Title: "Authentication Flow and Credential Handling"
```mermaid
graph TD
    subgraph "Client [workshop-frontend]"
        Login["LoginPage.tsx"]
        Signup["SignupPage.tsx"]
        Hash["passwordHash.ts"]
        Storage["localStorage"]
    end

    subgraph "Server [workshop-backend]"
        PublicApi["PublicApi Stub"]
        UserDO["UserDurableObject"]
    end

    Login -->|"hashPassword()"| Hash
    Hash -->|"login()"| PublicApi
    Signup -->|"createAccount()"| PublicApi
    PublicApi -->|"returns token"| UserDO
    UserDO -->|"store authToken"| Storage
```
Sources: [packages/workshop-frontend/src/LoginPage.tsx:31-55](), [packages/workshop-frontend/src/SignupPage.tsx:61-86](), [packages/workshop-frontend/src/main.tsx:22-46]()

## UI Architecture & Styling

The UI is built using the **Kumo** design system, a set of React components tailored for Cloudflare's internal tools, supplemented by Tailwind CSS for layout [packages/workshop-frontend/src/LoginPage.tsx:6-6]().

*   **App Shell**: A persistent sidebar and header manage navigation across Workspaces, Blueprints, and Gatekeeper apps, driven by TanStack Router file-based routes [packages/workshop-frontend/src/main.tsx:3-9]().
*   **Theming**: Supports Light and Dark modes with semantic color overrides and custom CSS variables [packages/workshop-frontend/src/main.tsx:8-12]().
*   **Sandbox Security**: Specialized views like Gadget UI frames utilize strict Content Security Policies (`frame-src srcdoc:;`) to securely isolate sandboxed applications [packages/workshop-frontend/index.html:8-8]().

Title: "Frontend Router and Component Shell Structure"
```mermaid
graph TD
    subgraph "TanStack Router"
        Root["main.tsx"]
        Index["Header.tsx"]
        Blueprints["blueprints.tsx"]
    end

    subgraph "Subsystem UI"
        Shell["App Shell & Navigation"]
        WorkspaceUI["Workspace & Gadget UI"]
        Chat["Chat Interface & Composer"]
        GatekeeperUI["GatekeeperModal"]
        AuthSettings["LoginPage.tsx & SignupPage.tsx"]
    end

    Root --> Index
    Index --> Shell
    Blueprints --> WorkspaceUI
```
Sources: [packages/workshop-frontend/src/main.tsx:1-9](), [packages/workshop-frontend/index.html:1-17]()

## Subsystems

The frontend application is divided into several functional subsystems, detailed in their respective child pages:

*   **[App Shell & Navigation](#4.1)**: Covers the application shell (`AppShell`, `Sidebar`, `Header`), route structure, Command Palette, `SidebarGadgetRow`, `UserMenu`, `OnboardingWizard`, blueprint/output/explore routes, and dynamic injection of gatekeeper apps [packages/workshop-frontend/src/components/Header.tsx:1-203](), [packages/workshop-frontend/src/routes/blueprints.tsx:1-30]().
*   **[Workspace & Gadget UI](#4.2)**: Covers the Gadget editor interface: `GadgetUI` iframe sandbox, `WorkpieceCodeInterface` (CodeMirror editor, FileBrowser, diffs, otClient), file transfers, Activity/action history, workspace open errors, and the `GadgetUseView`.
*   **[Chat Interface & Composer](#4.3)**: Covers `ChatInterface` rendering (markdown, live edit previews, compaction display), the `ChatComposer` with inline items and slash commands, attachment handling, format menu, and the home prompt flow.
*   **[Gatekeeper & Connection Management UI](#4.4)**: Covers `GatekeeperModal` (account chooser, resource configurator iframe flow), `BlueprintLandingPage` binding resolution, `ConnectConnectorModal`, `ResourcePicker`, `ObserverConfigModal`, `SandboxedResourceConfigurator`, and connection chips/icons.
*   **[Authentication & Settings UI](#4.5)**: Covers `LoginPage` (password + OAuth vendor buttons), `SignupPage`, `ProtectedRoute`/`AuthContext`/`useAuth`, `SettingsPage` (profile, avatar, password change), `AddModelModal`, admin models panel, billing/usage settings, `AdminPage`, and `ServerConfig`/branding injection [packages/workshop-frontend/src/LoginPage.tsx:1-187](), [packages/workshop-frontend/src/SignupPage.tsx:1-245]().

Sources: [packages/workshop-frontend/src/components/Header.tsx:1-203](), [packages/workshop-frontend/src/routes/blueprints.tsx:1-30](), [packages/workshop-frontend/src/LoginPage.tsx:1-187](), [packages/workshop-frontend/src/SignupPage.tsx:1-245]()

---

