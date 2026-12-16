<!-- source: DeepWiki mcp.deepwiki.com · repo block/buzz · page 3 Desktop Application · fetched 2026-11-19 -->

# Desktop Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release/desktop-candidate.json](.release/desktop-candidate.json)
- [CHANGELOG.md](CHANGELOG.md)
- [desktop/package.json](desktop/package.json)
- [desktop/playwright.config.ts](desktop/playwright.config.ts)
- [desktop/scripts/check-file-sizes.mjs](desktop/scripts/check-file-sizes.mjs)
- [desktop/src-tauri/Cargo.lock](desktop/src-tauri/Cargo.lock)
- [desktop/src-tauri/Cargo.toml](desktop/src-tauri/Cargo.toml)
- [desktop/src-tauri/src/commands/agent_discovery.rs](desktop/src-tauri/src/commands/agent_discovery.rs)
- [desktop/src-tauri/src/commands/agent_models.rs](desktop/src-tauri/src/commands/agent_models.rs)
- [desktop/src-tauri/src/commands/agents.rs](desktop/src-tauri/src/commands/agents.rs)
- [desktop/src-tauri/src/lib.rs](desktop/src-tauri/src/lib.rs)
- [desktop/src-tauri/src/managed_agents/discovery.rs](desktop/src-tauri/src/managed_agents/discovery.rs)
- [desktop/src-tauri/src/managed_agents/restore.rs](desktop/src-tauri/src/managed_agents/restore.rs)
- [desktop/src-tauri/src/managed_agents/runtime.rs](desktop/src-tauri/src/managed_agents/runtime.rs)
- [desktop/src-tauri/src/managed_agents/runtime/tests.rs](desktop/src-tauri/src/managed_agents/runtime/tests.rs)
- [desktop/src-tauri/src/managed_agents/types.rs](desktop/src-tauri/src/managed_agents/types.rs)
- [desktop/src-tauri/tauri.conf.json](desktop/src-tauri/tauri.conf.json)
- [desktop/src/app/AppShell.tsx](desktop/src/app/AppShell.tsx)
- [desktop/src/features/channels/ui/ChannelScreenHeader.tsx](desktop/src/features/channels/ui/ChannelScreenHeader.tsx)
- [desktop/src/features/chat/ui/ChatHeader.tsx](desktop/src/features/chat/ui/ChatHeader.tsx)
- [desktop/src/features/sidebar/ui/AppSidebar.tsx](desktop/src/features/sidebar/ui/AppSidebar.tsx)
- [desktop/src/features/sidebar/ui/CustomChannelSection.tsx](desktop/src/features/sidebar/ui/CustomChannelSection.tsx)
- [desktop/src/features/sidebar/ui/SidebarSection.tsx](desktop/src/features/sidebar/ui/SidebarSection.tsx)
- [desktop/src/shared/api/tauri.ts](desktop/src/shared/api/tauri.ts)
- [desktop/src/shared/api/types.ts](desktop/src/shared/api/types.ts)
- [desktop/src/testing/e2eBridge.ts](desktop/src/testing/e2eBridge.ts)
- [desktop/tests/helpers/bridge.ts](desktop/tests/helpers/bridge.ts)
- [mobile/CHANGELOG.md](mobile/CHANGELOG.md)
- [mobile/ios/Podfile](mobile/ios/Podfile)
- [mobile/ios/Podfile.lock](mobile/ios/Podfile.lock)
- [mobile/pubspec.lock](mobile/pubspec.lock)
- [mobile/pubspec.yaml](mobile/pubspec.yaml)

</details>





The Buzz desktop application is a cross-platform client built using the **Tauri** framework, combining a **Rust** backend with a **React 19** frontend. It is designed for high-performance messaging, agent interaction, and Nostr-native identity management.

The application follows a dual-process architecture: the Rust process manages the SQLite database, secret storage (keyring), and low-level networking (relay connections), while the React frontend handles complex UI state, virtualized timelines, and rich text editing.

---

### Architecture Overview

Buzz leverages Tauri's IPC (Inter-Process Communication) bridge to execute sensitive operations securely in Rust while preserving a fluid, responsive UI in React.

| Layer              | Technology           | Responsibility                                 |
|--------------------|----------------------|-----------------------------------------------|
| **Frontend UI**     | React 19, Tailwind CSS | Layout, component lifecycle, styling          |
| **State Management**| TanStack Query, Router | Server state caching, client-side routing     |
| **Desktop Bridge**  | Tauri 2.0            | Window management, IPC, native plugins        |
| **Rust Backend**    | Rust, `buzz-core`    | Nostr event signing, SQLite persistence, relay connections |
| **Local Storage**   | SQLite (`rusqlite`)  | Caching events, read states, community metadata |

This is reflected in `desktop/package.json` dependencies and `desktop/src-tauri/Cargo.toml` which outline the JavaScript/TypeScript and Rust dependencies respectively, establishing the dual-language ecosystem Buzz operates in.
Sources: [desktop/package.json:27-90](), [desktop/src-tauri/Cargo.toml:77-124]()

---

### System Architecture Diagram

This diagram illustrates the communication and responsibility separation between the React frontend and the Tauri/Rust backend services.

```mermaid
graph TD
  subgraph "Frontend (React/TypeScript)"
    AppShell["AppShell.tsx"]
    Router["TanStack Router"]
    QueryClient["TanStack Query"]
    TauriAPI["@tauri-apps/api"]
  end

  subgraph "Backend (Tauri/Rust)"
    TauriCore["Tauri Runtime"]
    AppState["AppState (Rust)"]
    SQLite["rusqlite (SQLite)"]
    Keyring["keyring-rs"]
    RelayConnection["Relay Connection"]
  end

  AppShell --> Router
  AppShell --> QueryClient
  QueryClient -- "IPC Invoke" --> TauriAPI
  TauriAPI -- "JSON-RPC" --> TauriCore
  TauriCore --> AppState
  AppState --> SQLite
  AppState --> Keyring
  AppState --> RelayConnection
```

Sources: [desktop/src/app/AppShell.tsx:110-130](), [desktop/src-tauri/src/lib.rs:56-78](), [desktop/src-tauri/tauri.conf.json:16-41]()

---

### Core Feature Areas

The desktop app is organized into several major UI domains, each managed by specialized React features and corresponding Tauri backend commands:

#### 1. App Shell & Navigation  
The root `AppShell` component coordinates user authentication, community switching, and global app state. It includes the `CommunityRail` for tenant context and handles global keyboard shortcuts, read state management, theming, and optimization techniques like deferred startup rendering.  
For details, see [App Shell, Navigation & Sidebar](#3.1).
Sources: [desktop/src/app/AppShell.tsx:110-130]()

#### 2. Messaging & Channel UI  
This area provides the interface for reading and composing messages inside channels. It uses Tiptap for rich text editing and Virtua for high-performance, anchored, virtualized timelines. It supports features such as threaded replies, drafts, reactions, emoji, advanced Markdown rendering with an image lightbox, and anchored scroll context.  
For details, see [Messaging & Channel UI](#3.2).
Sources: [desktop/package.json:58-63](), [desktop/package.json:88-88]()

#### 3. Channel Management & Members  
Supports full channel lifecycle management across multiple channel types (stream/forum/DM/ephemeral). Includes UI for channel creation, member list sidebars, mention autocompletion and revalidation, membership classification (distinguishing people vs. bots), and moderation features like bans and timeouts. Also includes a channel browser interface.  
For details, see [Channel Management & Members](#3.3).

#### 4. Home Feed & Inbox  
Provides a consolidated view of activity (thread grouping, notifications) and mail-style inbox interfaces. Employs a transformation pipeline to build Inbox items, categorizing them under “Needs Action” and “Agent Activity” to surface important unread notifications and actions.  
For details, see [Home Feed & Inbox](#3.4).

#### 5. Settings, Profile & Onboarding  
Covers user identity management, multiple settings panels (notifications, appearance, experimental features), onboarding flows (machine onboarding, identity setup, and community onboarding), profile popovers, presence, and update checking via the integrated `tauri-plugin-updater`.  
For details, see [Settings, Profile & Onboarding](#3.5).
Sources: [desktop/package.json:57-57]()

#### 6. Desktop Backend (Rust)  
The Rust backend crate `buzz-desktop` implements low-level functionality exposed via Tauri commands: AppState initialization, SQLite schema migrations, secret storage, relay connection management, media upload proxying, deep link handling, egress guard enforcement, and application-level build and release pipelines.  
For details, see [Desktop Backend (Tauri/Rust)](#3.6).
Sources: [desktop/src-tauri/src/lib.rs:3-55]()

#### 7. Projects, Workflows & Terminal Surfaces  
Contains the Projects view UI, repository panels, PR/issue lists, activity streams, and project git execution surfaces. Also supports workflows driven by the `buzz-workflow` crate and embedded terminal UI using the `buzz-terminal` crate and `TerminalBootstrap`.  
For details, see [Projects, Workflows & Terminal Surfaces](#3.7).
Sources: [desktop/src-tauri/Cargo.toml:115-115]()

---

### UI Component to Code Entity Mapping

This diagram relates natural language UI concepts with their primary source code entities, facilitating codebase navigation for developers.

```mermaid
graph LR
  subgraph "UI Space"
    Shell["Main Layout & Shell"]
    Sidebar["Sidebar Navigation"]
    Messaging["Messaging & Channels"]
    Agents["Agent Management UI"]
    E2E["End-to-End Test Bridge"]
  end

  subgraph "Code Entity Space"
    AppShell["AppShell.tsx"]
    AppSidebar["AppSidebar.tsx"]
    ChannelScreen["ChannelScreen.tsx"]
    ManagedAgents["managed_agents/runtime.rs"]
    E2EBridge["testing/e2eBridge.ts"]
  end

  Shell --> AppShell
  Sidebar --> AppSidebar
  Messaging --> ChannelScreen
  Agents --> ManagedAgents
  E2E --> E2EBridge
```

Sources: [desktop/src/app/AppShell.tsx:110-110](), [desktop/src/features/sidebar/ui/AppSidebar.tsx:78-78](), [desktop/src/features/chat/ui/ChatHeader.tsx:1-1](), [desktop/src-tauri/src/managed_agents/runtime.rs:130-150](), [desktop/src/testing/e2eBridge.ts:1-35]()

---

### Startup & Boot Sequence

The Buzz desktop app undergoes a precise initialization sequence:

1.  **Tokio Runtime Configuration**  
    On macOS, when the `mesh-llm` feature is enabled, a multi-threaded Tokio runtime with increased stack size (8 MiB) is initialized to prevent overflow faults during concurrent execution.  
    Sources: [desktop/src-tauri/src/lib.rs:100-116]()

2.  **Plugin Registration**  
    Essential Tauri plugins for window state persistence, deep-link handling, single-instance enforcement, and notifications are registered at startup.  
    Sources: [desktop/src-tauri/src/lib.rs:124-145]()

3.  **Initial Window Reveal**  
    The executable defers showing the main window until a stable geometry configuration and the first React render are complete, improving visual stability and user experience.  
    Sources: [desktop/src-tauri/src/lib.rs:147-173]()

4.  **Identity Resolution**  
    The backend locates persisted identities through secure storage mechanisms or defaults to local storage policies, ensuring users have cryptographic keys unlocked before UI interaction.  
    Sources: [desktop/src-tauri/src/lib.rs:56-56]()

5.  **E2E Test Bridge**  
    If running in the special `e2e` mode, the backend loads an IPC mock bridge (`e2eBridge.ts`) that simulates native commands for deterministic end-to-end testing environments.  
    Sources: [desktop/src/testing/e2eBridge.ts:1-33]()

6.  **Local Storage and Theming**  
    The React frontend runs localStorage quota recovery, migrates legacy community storage, applies theme preferences, and integrates startup state management prior to rendering the app shell.  
    Sources: [desktop/src/app/AppShell.tsx:110-130]()

Together, these steps ensure quick, stable startup while providing the complex synchronous infrastructure Buzz requires.

---

For more detailed technical descriptions of each major functional area, please refer to the corresponding child pages:

-   [App Shell, Navigation & Sidebar](#3.1)  
-   [Messaging & Channel UI](#3.2)  
-   [Channel Management & Members](#3.3)  
-   [Home Feed & Inbox](#3.4)  
-   [Settings, Profile & Onboarding](#3.5)  
-   [Desktop Backend (Tauri/Rust)](#3.6)  
-   [Projects, Workflows & Terminal Surfaces](#3.7)  

---

This overview establishes the foundation for understanding Buzz’s desktop architecture and how its Rust backend and React frontend collaborate through Tauri's IPC to enable its rich, performant experience.

---

