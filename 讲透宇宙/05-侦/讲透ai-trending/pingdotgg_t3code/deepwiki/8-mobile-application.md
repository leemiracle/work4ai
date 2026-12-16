<!-- source: DeepWiki mcp.deepwiki.com · repo pingdotgg/t3code · page 8 Mobile Application · fetched 2026-11-19 -->

# Mobile Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/mobile/modules/t3-native-controls/android/src/main/res/drawable/t3_usage.xml](apps/mobile/modules/t3-native-controls/android/src/main/res/drawable/t3_usage.xml)
- [apps/mobile/src/Stack.tsx](apps/mobile/src/Stack.tsx)
- [apps/mobile/src/components/ui/ScreenScrollView.tsx](apps/mobile/src/components/ui/ScreenScrollView.tsx)
- [apps/mobile/src/features/keyboard/useSoftKeyboardShowing.ts](apps/mobile/src/features/keyboard/useSoftKeyboardShowing.ts)
- [apps/mobile/src/features/settings/SettingsRouteScreen.tsx](apps/mobile/src/features/settings/SettingsRouteScreen.tsx)
- [apps/mobile/src/features/settings/SettingsWorkspaceLayout.android.tsx](apps/mobile/src/features/settings/SettingsWorkspaceLayout.android.tsx)
- [apps/mobile/src/features/settings/components/SettingsScreen.tsx](apps/mobile/src/features/settings/components/SettingsScreen.tsx)
- [apps/mobile/src/features/settings/useSettingsPageBack.ts](apps/mobile/src/features/settings/useSettingsPageBack.ts)
- [apps/mobile/src/features/threads/use-thread-list-v2-shelf-preferences.ts](apps/mobile/src/features/threads/use-thread-list-v2-shelf-preferences.ts)
- [apps/mobile/src/lib/storage.test.ts](apps/mobile/src/lib/storage.test.ts)
- [apps/mobile/src/persistence/mobile-preferences.ts](apps/mobile/src/persistence/mobile-preferences.ts)

</details>



The T3 Code mobile application is a React Native app built on the Expo framework (`apps/mobile/app.config.ts`), designed to extend AI-powered coding assistant capabilities into touch-optimized mobile and tablet form factors `[apps/mobile/src/Stack.tsx:1-50]()`. 

As a parent page, this section provides a high-level overview of the mobile app's architecture, native modules, and distribution pipelines. For detailed technical specifications, see the child pages:
- **[Mobile Architecture & Features](#8.1)** — Mobile app structure, thread navigation, composer flows, work log rendering, adaptive layouts, git sheets, file screens, and client-runtime integration.
- **[Mobile Native Modules](#8.2)** — apps/mobile/modules: Swift/Kotlin Expo modules (`t3-composer-editor`, `t3-terminal`), native controls, stack headers, attachment handling, and native static checks.
- **[Mobile Build & Distribution](#8.3)** — EAS builds, build profiles, fingerprinting, app config injection, and CI GitHub workflows.

---

## Mobile Architecture & Features

The mobile application acts as a first-class client within the T3 Code monorepo, communicating via WebSocket-based Effect RPC protocols with backend server runtimes. It leverages `@t3tools/client-runtime` to share domain state machines, session supervisors, and environment connection logic with desktop and web variants `[apps/mobile/src/Stack.tsx:1-75]()`. Navigation is managed through React Navigation stacks and custom view coordinators, while user preferences and selections are persisted locally using SQLite and secure storage `[apps/mobile/src/persistence/mobile-preferences.ts:98-144]()`.

```mermaid
---
title: "Mobile Client and Server Communication Architecture"
---
graph TD
    subgraph "Mobile App [apps/mobile]"
        RootStack["Stack.tsx"]
        ThreadRoute["ThreadRouteScreen.tsx"]
        AdaptiveLayout["AdaptiveWorkspaceLayout.tsx"]
    end
    subgraph "Shared Client Runtime"
        ClientRuntime["@t3tools/client-runtime"]
        Contracts["@t3tools/contracts"]
    end
    subgraph "Backend Server"
        WebSocketServer["ws.ts"]
        Orchestrator["Orchestrator.ts"]
    end

    RootStack --> ThreadRoute
    ThreadRoute --> AdaptiveLayout
    AdaptiveLayout --> ClientRuntime
    ClientRuntime --> Contracts
    ClientRuntime -- "WebSocket Effect RPC" --> WebSocketServer
    WebSocketServer --> Orchestrator
```

- `[apps/mobile/src/Stack.tsx:1-75]()` registers core navigation routes, top-level screen containers, and modal presentation hosts.
- `[apps/mobile/src/features/settings/SettingsRouteScreen.tsx:38-41]()` coordinates workspace settings and preferences navigation across devices.

For detailed breakdowns of thread interaction flows, work log rendering, git sheets, and adaptive layouts, see [Mobile Architecture & Features](#8.1).

Sources:
`[apps/mobile/src/Stack.tsx:1-75]()`  
`[apps/mobile/src/features/settings/SettingsRouteScreen.tsx:38-41]()`  
`[apps/mobile/src/persistence/mobile-preferences.ts:98-144]()`

---

## Mobile Native Modules

To achieve near-native performance for complex interactive components like rich text editors and embedded terminal emulators, the mobile app incorporates custom native modules located under `apps/mobile/modules`. These include Swift modules for iOS and Kotlin modules for Android that bridge platform-specific APIs into React Native components, such as `t3-composer-editor` and `t3-terminal` `[apps/mobile/src/Stack.tsx:50-80]()`.

```mermaid
---
title: "Native Module Integration Layer"
---
graph TD
    subgraph "React Native Layer"
        Stack["Stack.tsx"]
        Composer["t3-composer-editor"]
        Terminal["t3-terminal"]
    end
    subgraph "Native Platform Layer"
        SwiftIOS["Swift Modules (iOS)"]
        KotlinAndroid["Kotlin Modules (Android)"]
    end

    Stack --> Composer
    Stack --> Terminal
    Composer --> SwiftIOS
    Composer --> KotlinAndroid
    Terminal --> SwiftIOS
    Terminal --> KotlinAndroid
```

- Custom native controls and stack headers are implemented per platform to ensure native gesture navigation and high frame-rate rendering.
- Static checking scripts validate module interfaces and ensure type safety across the bridge boundary.

For complete documentation on Swift/Kotlin implementations, attachment handling, and native module verification, see [Mobile Native Modules](#8.2).

Sources:
`[apps/mobile/src/Stack.tsx:50-80]()`

---

## Build Configuration & Distribution

Native builds, application identifiers, bundle schemes, and variant-specific branding assets are configured centrally through Expo app configuration files. Automated build pipelines, EAS build profiles, fingerprinting for build caching, and store deployments are managed via CI workflows and release scripts `[apps/mobile/src/persistence/mobile-preferences.ts:1-30]()`.

```mermaid
---
title: "Mobile Build and Distribution Pipeline"
---
graph TD
    subgraph "Build Configuration"
        AppConfig["app.config.ts"]
        Preferences["mobile-preferences.ts"]
    end
    subgraph "EAS Build Infrastructure"
        Fingerprint["Build Fingerprinting"]
        TaskCache["infra/task-cache"]
    end
    subgraph "Continuous Integration"
        Workflow["GitHub Workflows"]
        AppStore["TestFlight / Google Play"]
    end

    AppConfig --> Fingerprint
    Preferences --> Fingerprint
    Fingerprint --> TaskCache
    TaskCache --> Workflow
    Workflow --> AppStore
```

- **App Variants & Branding**: Configures variant resolution (`development`, `preview`, `production`) and compiles icons, splash screens, and package identifiers.
- **Continuous Integration**: Automates EAS builds, native fingerprint calculation, caching via `infra/task-cache`, and store publishing.

For complete documentation on EAS profiles, fingerprinting, CI workflows, and client caching, see [Mobile Build & Distribution](#8.3).

Sources:
`[apps/mobile/src/persistence/mobile-preferences.ts:1-30]()`

---

