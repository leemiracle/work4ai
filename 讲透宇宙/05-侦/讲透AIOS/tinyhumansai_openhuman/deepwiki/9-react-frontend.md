<!-- source: DeepWiki mcp.deepwiki.com · repo tinyhumansai/openhuman · page 9 React Frontend · fetched 2026-11-16 -->

# React Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/App.tsx](app/src/App.tsx)
- [app/src/AppRoutes.auth.test.tsx](app/src/AppRoutes.auth.test.tsx)
- [app/src/AppRoutes.tsx](app/src/AppRoutes.tsx)
- [app/src/AppRoutes.webhooks.test.tsx](app/src/AppRoutes.webhooks.test.tsx)
- [app/src/__tests__/App.boot.test.tsx](app/src/__tests__/App.boot.test.tsx)
- [app/src/components/routing/ForwardSearch.tsx](app/src/components/routing/ForwardSearch.tsx)
- [app/src/components/settings/hooks/useSettingsNavigation.ts](app/src/components/settings/hooks/useSettingsNavigation.ts)
- [app/src/components/settings/layout/settingsNavIcons.tsx](app/src/components/settings/layout/settingsNavIcons.tsx)
- [app/src/components/settings/panels/DeveloperOptionsPanel.tsx](app/src/components/settings/panels/DeveloperOptionsPanel.tsx)
- [app/src/components/settings/settingsRouteElements.tsx](app/src/components/settings/settingsRouteElements.tsx)
- [app/src/components/settings/settingsRouteRegistry.ts](app/src/components/settings/settingsRouteRegistry.ts)
- [app/src/pages/Settings.tsx](app/src/pages/Settings.tsx)
- [app/src/pages/WebCallbackPage.tsx](app/src/pages/WebCallbackPage.tsx)
- [app/src/pages/__tests__/WebCallbackPage.test.tsx](app/src/pages/__tests__/WebCallbackPage.test.tsx)
- [app/src/services/__tests__/coreHealthMonitor.test.ts](app/src/services/__tests__/coreHealthMonitor.test.ts)
- [app/src/services/__tests__/internetStatusListener.test.ts](app/src/services/__tests__/internetStatusListener.test.ts)
- [app/src/services/api/threadApi.test.ts](app/src/services/api/threadApi.test.ts)
- [app/src/services/api/threadApi.ts](app/src/services/api/threadApi.ts)
- [app/src/services/internetStatusListener.ts](app/src/services/internetStatusListener.ts)
- [app/src/store/__tests__/accountsSlice.core.test.ts](app/src/store/__tests__/accountsSlice.core.test.ts)
- [app/src/store/__tests__/deepLinkAuthState.test.ts](app/src/store/__tests__/deepLinkAuthState.test.ts)
- [app/src/store/__tests__/threadSlice.test.ts](app/src/store/__tests__/threadSlice.test.ts)
- [app/src/store/deepLinkAuthState.ts](app/src/store/deepLinkAuthState.ts)
- [app/src/store/index.ts](app/src/store/index.ts)
- [app/src/store/threadSlice.ts](app/src/store/threadSlice.ts)
- [app/src/test/test-utils.tsx](app/src/test/test-utils.tsx)
- [app/src/types/thread.ts](app/src/types/thread.ts)
- [app/src/utils/hashRouterBootstrap.test.ts](app/src/utils/hashRouterBootstrap.test.ts)
- [app/src/utils/hashRouterBootstrap.ts](app/src/utils/hashRouterBootstrap.ts)

</details>



The OpenHuman frontend is a **Vite + React** single-page application (SPA) that functions as the primary UI layer for interacting with the Rust core runtime. It is hosted primarily within a **Tauri v2** desktop shell but also supports mobile environments with adapted transport. The frontend manages the user experience, application state, and communication plumbing across core RPC, real-time Socket.IO events, and webview accounts.

This page provides a high-level overview of the React frontend's architecture, including the boot sequence, provider chain, routing, Redux store structure, shell layout, and main feature areas. Detailed implementation and design notes for each sub-area are available in the linked child pages.

---

## Application Boot Sequence and Provider Chain

The root React component is defined in `app/src/App.tsx`. It sets up a layered provider chain that initializes services and context in a clearly ordered sequence:

1. **Sentry.ErrorBoundary**: Catches React render errors and reports them with a fallback UI.
2. **Provider (Redux store)**: Provides the global Redux store enabling app-wide state management.
3. **PersistGate**: Waits for the Redux-Persist store to rehydrate persisted slices before rendering the app.
4. **ThemeProvider**: Supplies theme tokens and manages sunlight/dark mode preferences.
5. **I18nProvider**: Sets up localization context with multi-language support.
6. **BootCheckGate**: Gates rendering until core sidecar boot snapshot and health check complete.
7. **CoreStateProvider**: Provides reactive core connection state, authentication, session, and onboarding info.
8. **SocketProvider**: Manages the Socket.IO real-time communication channel (desktop only).
9. **ChatRuntimeProvider**: Orchestrates chat runtime events, tool timelines, and approval workflows.
10. **Router (HashRouter)**: Provides client-side routing with hash-based navigation.
11. **CommandProvider**: Enables command palette context for UI commands.
12. **ServiceBlockingGate**: Blocks access until required backend services are fully configured.

Additional service managers like `DictationHotkeyManager` and `PttHotkeyManager` initialize conditionally for desktop. There are also overlays for Initialization progress, Keyring permission prompts, announcements, and security banners.

Notably, on mobile platforms, the `SocketProvider` is omitted and socket events are relayed differently to avoid connection errors.

This authoritative provider chain is documented inline within `App.tsx` and is critical for app lifecycle and feature initialization.

```mermaid
graph TD
  subgraph ProviderChain [app/src/App.tsx:90-140]
    SentryErrorBoundary["1. Sentry.ErrorBoundary<br/>(ErrorCatch)"]
    ReduxProvider["2. Provider<br/>(Redux store)"]
    PersistGate["3. PersistGate<br/>(Redux-Persist)"]
    ThemeProvider["4. ThemeProvider<br/>(Theme management)"]
    I18nProvider["5. I18nProvider<br/>(Localization)"]
    BootCheckGate["6. BootCheckGate<br/>(Core health gating)"]
    CoreStateProvider["7. CoreStateProvider<br/>(Core snapshot state)"]
    SocketProvider["8. SocketProvider<br/>(Socket.IO events)<br/>(desktop only)"]
    ChatRuntimeProvider["9. ChatRuntimeProvider<br/>(Chat runtime events)"]
    Router["10. Router (HashRouter)"]
    CommandProvider["11. CommandProvider<br/>(Command palette)"]
    ServiceBlockingGate["12. ServiceBlockingGate<br/>(Backend readiness)"]
  end
  SentryErrorBoundary --> ReduxProvider --> PersistGate --> ThemeProvider --> I18nProvider --> BootCheckGate --> CoreStateProvider --> SocketProvider --> ChatRuntimeProvider --> Router --> CommandProvider --> ServiceBlockingGate
```

Sources: [app/src/App.tsx:55-154]()

---

## Routing Structure and Navigation

Routing is handled via React Router's `HashRouter` with the main route definitions located in `app/src/AppRoutes.tsx`. The routing is split based on platform:

- **Mobile (iOS/Android)**: Uses a simplified routing set defined in `AppRoutesIOS`.
- **Desktop**: Contains a rich route table serving all main app features.

Key top-level routes include:

| Route Path       | Description                                            |
|------------------|--------------------------------------------------------|
| `/`              | Public Welcome / Landing page (redirects if logged in) |
| `/auth`, `/callback` | OAuth and deep-link callback handlers               |
| `/onboarding/*`  | Multi-step onboarding wizard, protected route           |
| `/chat`          | Unified chat interface combining agents & channels      |
| `/brain`         | Memory knowledge graph and insights                      |
| `/flows`         | Workflow list and canvas UI                              |
| `/settings/*`    | Full page settings host with nested panel routing       |
| `/connections`   | Skills and integration management                        |
| `/workflows/run` | Workflow runner page                                    |

Redirects are carefully handled; for instance, `/skills` redirects to `/connections` for backward compatibility.

The settings route subtree is large and maintained separately (see child page). It uses nested routing with wrapper components to provide consistent layout and scroll handling.

```mermaid
graph TD
  AppRoutes["AppRoutes (app/src/AppRoutes.tsx)"] --> MobileRoutes["AppRoutesIOS (mobile)"]
  AppRoutes --> DesktopRoutes["Desktop routes"]

  DesktopRoutes --> WelcomeRoute["/ (Welcome public route)"]
  DesktopRoutes --> AuthRoutes["/auth, /callback (OAuth handlers)"]
  DesktopRoutes --> OnboardingRoute["/onboarding/* (Wizard)"]
  DesktopRoutes --> ChatRoute["/chat (Unified Chat)"]
  DesktopRoutes --> BrainRoute["/brain (Memory graph)"]
  DesktopRoutes --> FlowsRoute["/flows/* (Workflows)"]
  DesktopRoutes --> SettingsRoute["/settings/* (Settings host)"]
  DesktopRoutes --> ConnectionsRoute["/connections (Skills)"]
  DesktopRoutes --> WorkflowsRunRoute["/workflows/run (Runner)"]
```

Sources: [app/src/AppRoutes.tsx:40-173](), [app/src/pages/Settings.tsx:1-30]()

---

## Redux Store and State Persistence

The frontend state is managed with Redux Toolkit in `app/src/store/index.ts`. The store is composed from multiple slices, each serving a domain of the UI or data state:

- `accountsSlice` — User accounts and session info.
- `threadSlice` — Chat threads and messages.
- `chatRuntimeSlice` — Chat runtime ephemeral state.
- `layoutSlice` — UI layout details (two-pane geometry, sidebar).
- `themeSlice` — Theme settings and preferences.
- `mascotSlice` — Assistant mascot appearance and voice.
- `personaSlice` — User persona and profiles.
- `notificationSlice` — Notifications and user preferences.
- `coreModeSlice` — Core connection mode (pre-login, local/remote).
- `socketSlice` — Socket connection state.
- `connectivitySlice` — Network status and health.
- `channelConnectionsSlice` — Messaging channel connections.
- `pttSlice` — Push-to-talk hotkey state.

The store incorporates `redux-persist` to persist many slices, using a **user-scoped storage adapter** to isolate state per logged-in user, preventing data leaks across sessions. Some Redux slices, such as coreMode and theme, are persisted globally for all users using plain localStorage. Each persist config specifies whitelist keys and uses custom storage instances to ensure the correct scoping.

This architecture ensures user experience continuity, rehydrating recent chat selections, layout preferences, and assistant states on reload.

```mermaid
graph TD
  Store["Redux Store (app/src/store/index.ts)"]
  subgraph ReduxSlices
    AccountSlice["accountsSlice"]
    ThreadSlice["threadSlice"]
    ChatRuntimeSlice["chatRuntimeSlice"]
    LayoutSlice["layoutSlice"]
    ThemeSlice["themeSlice"]
    MascotSlice["mascotSlice"]
    PersonaSlice["personaSlice"]
    NotificationSlice["notificationSlice"]
    CoreModeSlice["coreModeSlice"]
    SocketSlice["socketSlice"]
    ConnectivitySlice["connectivitySlice"]
    ChannelConnectionsSlice["channelConnectionsSlice"]
    PttSlice["pttSlice"]
  end

  Store --> ReduxSlices
  ReduxSlices --> UserScopedStorage["userScopedStorage (IndexedDB/LocalStorage)"]
  CoreModeSlice --> LocalStorageGlobal["localStorage (global)"]
  ThemeSlice --> LocalStorageGlobal

  classDef persist fill:#eee,stroke:#333,stroke-width:1px
  UserScopedStorage:::persist
  LocalStorageGlobal:::persist
```

Sources: [app/src/store/index.ts:1-183]()

---

## Shell Layout and Sidebar Navigation

The desktop app shell combines multiple composable UI components to form the overall workspace layout:

- **AppSidebar**: Vertical sidebar hosting navigation rails and dynamic sidebar slots.
- **SidebarNav**: The navigation tree inside the sidebar.
- **RootShellLayout**: Top-level two-pane layout managing the sidebar and main content area.
- **TwoPaneNav**: Pane controller for managing sidebar and primary page split.

These layout components enable features like two-pane resizing, dynamic slot injection, and responsive presentation. The sidebar navigation is tightly integrated with the route registry, including settings panels and developer routes, ensuring consistent navigation state and active highlighting.

For the i18n-aware sidebar icons, stable SVGs keyed by route ID are maintained centrally in `settingsNavIcons.tsx`.

Sources: [app/src/components/layout/shell/AppSidebar.tsx](), [app/src/components/layout/shell/RootShellLayout.tsx](), [app/src/components/layout/shell/SidebarSlot.tsx](), [app/src/components/settings/layout/settingsNavIcons.tsx]()

---

## Main Feature Surfaces

The React frontend hosts multiple distinct but integrated feature surfaces:

| Feature Area           | Description & Components                                                                                         | Child Page Reference    |
|-----------------------|------------------------------------------------------------------------------------------------------------------|------------------------|
| **App Shell & Routing** | Boot sequence, Redux store persistence, provider chain, core mode gating, sidebar layout, and route guards.      | [App Shell, Routing & State Management](#9.1) |
| **Core RPC Client & Runtime Providers** | Core JSON-RPC client handling authentication, token renewal, error classification, plus CoreStateProvider and ChatRuntimeProvider managing core snapshots and chat events. | [Core RPC Client & Runtime Providers](#9.2) |
| **Chat & Conversations UI** | The Thread component for assistant UI, conversation containers, chat transcript views, token stats, attachment management, subagent tool timelines.                      | [Chat & Conversations UI](#9.3)               |
| **Onboarding, Auth & Deep Links** | Onboarding wizard with multiple steps: Welcome, Skills selection, Context gathering. OAuth provider buttons, loopback and deep-link handling, walkthrough UI and modals.                | [Onboarding, Auth & Deep Links](#9.4)          |
| **Settings, Notices & Developer Options** | The settings route registry and layout, AI/provider panels, voice/persona/privacy/permissions panels, developer options, notice center.                                         | [Settings, Notices & Developer Options](#9.5)  |
| **Notifications, Rewards, Billing & Feedback** | Notification center and slice, native desktop notification routing, rewards and referral UIs, billing, subscription management, cost dashboard, feedback board.                  | [Notifications, Rewards, Billing & Feedback](#9.6) |
| **Design System, Theming & UI Primitives** | Tailwind-based design tokens, UI primitives like Sidebar, Dialog, Select, Switch, Alert, MeshGradient, theme studio panels.                                    | [Design System, Theming & UI Primitives](#9.7) |
| **Internationalisation (i18n)** | I18nProvider and useT() localization hooks, TranslationMap types, English fallback, coverage and translation tooling.                                              | [Internationalisation (i18n)](#9.8)             |

Each surface relies on the provider chain and the central Redux store to maintain reactive and performant UI.

---

## Overview Diagrams: From User Concepts to Code

**1. Natural Language to React Frontend Code Entities**

```mermaid
graph TD
  User["User action / interaction"]
  UI["React UI Components"]
  State["Redux Store (state & slices)"]
  Core["Rust Core Sidecar"]
  Socket["Socket.IO events"]

  User --> UI
  UI --> State
  State --> UI
  UI -. JSON-RPC calls .-> Core
  Core -. Socket.IO events .-> Socket
  Socket -. ChatRuntimeProvider updates .-> State
```

**2. System Names to Specific React Code Entities**

```mermaid
graph TD
  Sentry["Sentry.ErrorBoundary (App.tsx)"]
  Redux["Redux Provider (store/index.ts)"]
  PersistGate["PersistGate (store persisted state)"]
  Theme["ThemeProvider (app/src/providers/ThemeProvider.tsx)"]
  I18n["I18nProvider (app/src/lib/i18n/I18nContext.tsx)"]
  BootGate["BootCheckGate (app/src/components/BootCheckGate)"]
  CoreState["CoreStateProvider (app/src/providers/CoreStateProvider.tsx)"]
  SocketProv["SocketProvider (app/src/providers/SocketProvider.tsx)"]
  ChatRuntime["ChatRuntimeProvider (app/src/providers/ChatRuntimeProvider.tsx)"]
  RouterComp["Router HashRouter (react-router-dom)"]
  CmdProvider["CommandProvider (app/src/components/commands/CommandProvider.tsx)"]
  ServiceBlock["ServiceBlockingGate (app/src/components/daemon/ServiceBlockingGate.tsx)"]

  Sentry --> Redux --> PersistGate --> Theme --> I18n --> BootGate --> CoreState --> SocketProv --> ChatRuntime --> RouterComp --> CmdProvider --> ServiceBlock
```

Sources: [app/src/App.tsx:50-160](), [app/src/store/index.ts:1-200]()

---

## More Information

This page is a high-level overview and does not delve into detailed technical aspects of each subsystem.

For comprehensive technical details, see the following child pages:

- [App Shell, Routing & State Management](#9.1) — Covers the boot steps in `main.tsx`, provider chains, routing setup with role-based guards, persistent Redux slices scoped per user, and UI shell components like sidebars and two-pane layouts.

- [Core RPC Client & Runtime Providers](#9.2) — Describes core RPC client behaviors including URL/token resolution, auth expiry handling, and runtime providers like `CoreStateProvider` and `ChatRuntimeProvider` managing core snapshots and socket events.

- [Chat & Conversations UI](#9.3) — Details assistant chat UI components, conversations list, transcript rendering, message composer with token counts, attachments, and interaction with tool timelines and subagent flows.

- [Onboarding, Auth & Deep Links](#9.4) — Shows onboarding flows, OAuth integration, deep link handling, walkthrough UI, and modal overlays for new user experience.

- [Settings, Notices & Developer Options](#9.5) — Explains the elaborate settings routing, grouped settings panels, developer-only options, notice center, and user preference screens.

- [Notifications, Rewards, Billing & Feedback](#9.6) — Covers notification infrastructure and UI, referral programs, billing management, cost dashboards, and feedback boards.

- [Design System, Theming & UI Primitives](#9.7) — Describes theming tokens, reusable UI primitive components, coded design tokens, and dev tooling for style and layout consistency.

- [Internationalisation (i18n)](#9.8) — Explains the i18n context provider, translation key maps, locale files, fallback mechanisms, and translation coverage tooling.

---

This overview highlights the React frontend’s architecture within OpenHuman, describing its core technical building blocks, communication paths, and feature organization while directing readers to detailed subpages for each major domain.

---

# References

- app/src/App.tsx [1-142]()
- app/src/AppRoutes.tsx [1-173]()
- app/src/store/index.ts [1-183]()
- app/src/components/settings/panels/DeveloperOptionsPanel.tsx [1-188]()
- app/src/components/settings/settingsRouteElements.tsx [1-122]()
- app/src/components/settings/hooks/useSettingsNavigation.ts [1-172]()
- app/src/components/settings/settingsRouteRegistry.ts [1-194]()

---

