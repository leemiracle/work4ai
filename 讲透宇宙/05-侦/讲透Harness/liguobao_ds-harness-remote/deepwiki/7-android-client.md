<!-- source: DeepWiki mcp.deepwiki.com · repo liguobao/ds-harness-remote · page 7 Android Client · fetched 2026-11-13 -->

# Android Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/android/App.tsx](apps/android/App.tsx)
- [apps/android/README.md](apps/android/README.md)
- [apps/android/src/screens/connection-hero.tsx](apps/android/src/screens/connection-hero.tsx)
- [apps/android/src/screens/device-screens.tsx](apps/android/src/screens/device-screens.tsx)
- [apps/android/src/screens/setup-screens.tsx](apps/android/src/screens/setup-screens.tsx)
- [apps/android/src/screens/workspaces-screen.tsx](apps/android/src/screens/workspaces-screen.tsx)
- [apps/android/src/services/storage.ts](apps/android/src/services/storage.ts)
- [apps/android/src/state/store.ts](apps/android/src/state/store.ts)
- [apps/android/src/types.ts](apps/android/src/types.ts)
- [apps/android/src/ui/components.tsx](apps/android/src/ui/components.tsx)

</details>



The Android client (`apps/android/`) is a React Native and Expo SDK mobile application providing secure, end-to-end encrypted remote access to DeepSeek Harness workspaces and Codex app-server domains [apps/android/README.md:1-5](). It handles identity persistence, device credential management, adaptive transport negotiation, and multi-backend chat sessions from mobile devices [apps/android/README.md:9-50]().

Sources: `[apps/android/README.md:1-50]()`

## Architecture and Navigation Overview

The application bootstrap initializes localized strings, verifies browse memory, and mounts the root navigation container [apps/android/App.tsx:47-65](). The routing state machine transitions between server setup, device discovery, host workspaces, and chat screens [apps/android/App.tsx:36-46](). 

### Diagram: Mobile App Architecture and State Flow
```mermaid
graph TD
    AppRoot["App.tsx:App"] --> AppShell["App.tsx:AppShell"]
    AppShell --> Navigator["App.tsx:AppNavigator"]
    Navigator --> StateStore["store.ts:useAppStore"]
    StateStore --> Runtime["store.ts:SessionRuntime"]
    Runtime --> Connection["connection.ts:ConnectionManager"]
```
Sources: `[apps/android/App.tsx:47-78](), [apps/android/src/state/store.ts:18-31]()`

### Diagram: Screen Navigation Flow
```mermaid
graph LR
    Setup["setup-screens.tsx:ServerSetupScreen"] --> Devices["device-screens.tsx:DevicesScreen"]
    Devices --> Connecting["App.tsx:Route-connecting"]
    Connecting --> Workspaces["workspaces-screen.tsx:WorkspacesScreen"]
    Workspaces --> Chat["chat-screen.tsx:ChatScreen"]
```
Sources: `[apps/android/App.tsx:36-46](), [apps/android/src/screens/device-screens.tsx:34-39](), [apps/android/src/screens/workspaces-screen.tsx:32-44]()`

---

## 7.1. App Shell, Navigation and State Store

The application shell establishes safe area contexts, theme providers, and the top-level route stack inside `App.tsx` [apps/android/App.tsx:47-78](). Global application state is managed by Zustand via `useAppStore` in `apps/android/src/state/store.ts`, combining slices for connections, sessions, accounts, workspaces, and preferences [apps/android/src/state/store.ts:31-48]().

For details, see [App Shell, Navigation and State Store](#7.1).

Sources: `[apps/android/App.tsx:47-78](), [apps/android/src/state/store.ts:31-48]()`

---

## 7.2. Chat Experience

The chat interface coordinates active conversation threads, streaming transcripts, message composers, and rich UI cards [apps/android/README.md:35-44](). It processes native session events, tool calls, reasoning traces, and image attachments across multiple agent backends including Harness and CodeX [apps/android/README.md:45-50]().

For details, see [Chat Experience](#7.2).

Sources: `[apps/android/README.md:35-50]()`

---

## 7.3. Devices, Hosts and Workspaces Screens

The device management and workspace screens handle server authentication, device discovery, host renaming, session drawers, and file/terminal panels [apps/android/README.md:26-39](). Users can browse directory trees, preview markdown and PDF files, and switch between active workspaces and remote hosts [apps/android/README.md:35-41]().

For details, see [Devices, Hosts and Workspaces Screens](#7.3).

Sources: `[apps/android/README.md:26-41]()`

---

## 7.4. Android Services and Connectivity

The connectivity layer implements connection management, remote runtimes, connection recovery, and API integrations [apps/android/README.md:33-52](). It manages network routes, browse memory persistence, auto-connect logic, and session tools for remote interaction [apps/android/README.md:51-52]().

For details, see [Android Services and Connectivity](#7.4).

Sources: `[apps/android/README.md:33-52]()`

---

## 7.5. Native Modules, Theming and Localization

The native integration layer provides Expo configuration plugins (`with-remote-foreground-service`), Kotlin-based foreground services for live-task notifications, a dynamic theme system, markdown/code rendering engines, and localized language catalogs [apps/android/README.md:52-62]().

For details, see [Native Modules, Theming and Localization](#7.5).

Sources: `[apps/android/README.md:52-62]()`

---

