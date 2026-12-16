<!-- source: DeepWiki mcp.deepwiki.com · repo stablyai/orca · page 10 Mobile Companion App · fetched 2026-11-19 -->

# Mobile Companion App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/mobile-android-release.yml](.github/workflows/mobile-android-release.yml)
- [.github/workflows/release-mirror-r2.yml](.github/workflows/release-mirror-r2.yml)
- [config/scripts/release/publication/mirror-release-to-r2.sh](config/scripts/release/publication/mirror-release-to-r2.sh)
- [mobile/README.md](mobile/README.md)
- [mobile/app.config.js](mobile/app.config.js)
- [mobile/app.json](mobile/app.json)
- [mobile/fastlane/Fastfile](mobile/fastlane/Fastfile)
- [mobile/fingerprint.config.js](mobile/fingerprint.config.js)
- [mobile/google-services.json](mobile/google-services.json)
- [mobile/modules/orca-play-store-presence/android/src/main/java/expo/modules/orcaplaystorepresence/OrcaPlayStorePresenceModule.kt](mobile/modules/orca-play-store-presence/android/src/main/java/expo/modules/orcaplaystorepresence/OrcaPlayStorePresenceModule.kt)
- [mobile/modules/orca-play-store-presence/src/index.ts](mobile/modules/orca-play-store-presence/src/index.ts)
- [mobile/plugins/android-navigation-bar-theme.js](mobile/plugins/android-navigation-bar-theme.js)
- [mobile/plugins/android-release-signing.js](mobile/plugins/android-release-signing.js)
- [mobile/plugins/android-window-density.js](mobile/plugins/android-window-density.js)
- [mobile/scripts/native-build-cache.cjs](mobile/scripts/native-build-cache.cjs)
- [mobile/scripts/native-build-cache.test.ts](mobile/scripts/native-build-cache.test.ts)
- [mobile/scripts/native-client.mjs](mobile/scripts/native-client.mjs)
- [mobile/scripts/prepare-android-release.mjs](mobile/scripts/prepare-android-release.mjs)
- [mobile/src/app-move/new-app-download.ts](mobile/src/app-move/new-app-download.ts)
- [mobile/src/app-update/app-update-runtime.ts](mobile/src/app-update/app-update-runtime.ts)
- [mobile/src/app-update/github-release-update-source.ts](mobile/src/app-update/github-release-update-source.ts)
- [mobile/src/app-update/google-play-preference.test.ts](mobile/src/app-update/google-play-preference.test.ts)
- [mobile/src/app-update/google-play-preference.ts](mobile/src/app-update/google-play-preference.ts)
- [mobile/src/app-update/use-wall-app-update.ts](mobile/src/app-update/use-wall-app-update.ts)
- [mobile/src/app-update/use-wall-app-update.web.ts](mobile/src/app-update/use-wall-app-update.web.ts)
- [mobile/src/components/host-connection/ProtocolBlockScreen.tsx](mobile/src/components/host-connection/ProtocolBlockScreen.tsx)
- [mobile/src/diagnostics/connection-diagnostics-submission.ts](mobile/src/diagnostics/connection-diagnostics-submission.ts)
- [mobile/src/i18n/locales/de.json](mobile/src/i18n/locales/de.json)
- [mobile/src/i18n/locales/en.json](mobile/src/i18n/locales/en.json)
- [mobile/src/i18n/locales/es.json](mobile/src/i18n/locales/es.json)
- [mobile/src/i18n/locales/fr.json](mobile/src/i18n/locales/fr.json)
- [mobile/src/i18n/locales/ja.json](mobile/src/i18n/locales/ja.json)
- [mobile/src/i18n/locales/ko.json](mobile/src/i18n/locales/ko.json)
- [mobile/src/i18n/locales/pt.json](mobile/src/i18n/locales/pt.json)
- [mobile/src/i18n/locales/ru.json](mobile/src/i18n/locales/ru.json)
- [mobile/src/i18n/locales/tr.json](mobile/src/i18n/locales/tr.json)
- [mobile/src/i18n/locales/zh-Hant.json](mobile/src/i18n/locales/zh-Hant.json)
- [mobile/src/i18n/locales/zh.json](mobile/src/i18n/locales/zh.json)

</details>



The **Mobile Companion App** is a React Native (Expo) application located in `mobile/` [mobile/app.json:1-10]() that serves as a mobile "second screen" and control plane for the Orca desktop environment. It enables real-time monitoring and interaction with AI agents, worktrees, and terminals on desktop hosts via an authenticated WebSocket/RPC connection.

For detailed implementations, refer to the child pages:
- **[Mobile Transport & Pairing](#10.1)** — WebSocket/RPC transport, QR/deep-link pairing, authorization grants, and credential storage.
- **[Mobile Terminal & UI](#10.2)** — TerminalWebView/xterm bridge, session screens, streaming subscription protocol, settings, and notifications.
- **[Mobile Source Control & Tasks](#10.3)** — Mobile source control surfaces, diff review workflows, and task provider integrations (GitHub, Linear, Jira).

---

## Architecture Overview

The mobile application acts as an RPC client communicating with the desktop main process runtime server, handling deep-link URLs, push notifications, and local storage preferences. The core application entry point is `mobile/app/index.tsx` [mobile/app/index.tsx:1-3](), which renders the home navigation container. Navigation within the app, including host-specific screens like `HostListScreen` [mobile/app/h/[hostId]/index.tsx:22-59]() and `MobileTasksRoute` [mobile/app/h/[hostId]/tasks.tsx:15-49](), is managed by `expo-router` as declared in `mobile/app.json` [mobile/app.json:102-102](). Localization catalogs are defined under `mobile/src/i18n/locales/` [mobile/app.json:11-23]().

### Diagram 1: Mobile Companion Component Topology

```mermaid
graph TD
    MobileHomeScreen["MobileHomeScreen [mobile/app/index.tsx]"] --> HostListScreen["HostListScreen [mobile/app/h/[hostId]/index.tsx]"]
    MobileHomeScreen --> MobileTasksRoute["MobileTasksRoute [mobile/app/h/[hostId]/tasks.tsx]"]
    HostListScreen --> MobileWebShellScreen["MobileWebShellScreen [mobile/src/mobile-web-shell/MobileWebShellScreen.tsx]"]
    MobileTasksRoute --> MobileWebShellScreen
    HostListScreen --> HostScreen["HostScreen [mobile/src/host-screen/HostScreen.tsx]"]
    MobileTasksRoute --> MobileTasksScreen["MobileTasksScreen [mobile/src/tasks/MobileTasksScreen.tsx]"]
```
Sources: [mobile/app/index.tsx:1-3](), [mobile/app/h/[hostId]/index.tsx:22-59](), [mobile/app/h/[hostId]/tasks.tsx:15-49](), [mobile/app.json:102-102]().

---

## Core Subsystems

### 1. Transport & Pairing

The app handles secure host onboarding via QR code scanning or deep-link uniform resource locators (`orca://pair?...`). Once a pairing offer is confirmed, the client establishes a persistent connection. The `MobileHostCard` component [mobile/src/components/MobileHostCard.tsx:13-41]() displays the connection status and provides actions for paired hosts.

For detailed pairing flow logic, QR code deep-linking, authorization grant handling, and host registry storage, see **[Mobile Transport & Pairing](#10.1)**.

Sources: [mobile/src/components/MobileHostCard.tsx:13-41]().

---

### 2. Terminal Streaming & UI

Terminal sessions are rendered via web-based terminal bridges supporting custom font scales, auto-restore fit timers, and terminal autocomplete preferences. The application supports multi-language UI localization via catalog configuration in `mobile/app.json` [mobile/app.json:11-23]() and translated strings in `mobile/src/i18n/locales/en.json` [mobile/src/i18n/locales/en.json:1-15]().

For comprehensive coverage of the terminal streaming protocol, `TerminalWebView`, viewport refitting, and notification channels, see **[Mobile Terminal & UI](#10.2)**.

Sources: [mobile/app.json:11-23](), [mobile/src/i18n/locales/en.json:1-15]().

---

### 3. Source Control & Tasks

The mobile app surfaces source control diff review screens and integrates with remote task trackers to give developers full visibility into active work items while away from their primary workstations. The `MobileTasksRoute` [mobile/app/h/[hostId]/tasks.tsx:15-49]() handles navigation to task-related screens, rendering task management dashboards and provider integrations.

For full details on diff navigation and task provider integrations, see **[Mobile Source Control & Tasks](#10.3)**.

Sources: [mobile/app/h/[hostId]/tasks.tsx:15-49]().

---

## Release Pipeline & CI/CD

The mobile application utilizes Fastlane and GitHub Actions to automate multi-platform builds and releases. Application metadata, permissions, and build plugins are centrally configured in `mobile/app.json` [mobile/app.json:1-161]().

### iOS and Android Release Workflows

- **iOS Releases:** Managed via workflows and Fastlane [mobile/fastlane/Fastfile:1-35](). It provisions distribution certificates in an ephemeral keychain, builds the workspace via Xcode, and uploads binaries to TestFlight with closed-train validation guards.
- **Android Releases:** Managed via Gradle build tasks and release scripts like `prepare-android-release.mjs` [mobile/scripts/prepare-android-release.mjs](), publishing APK artifacts and managing application presence properties via native modules [mobile/modules/orca-play-store-presence/android/src/main/java/expo/modules/orcaplaystorepresence/OrcaPlayStorePresenceModule.kt]().

### Diagram 2: Release Pipeline Code Entities

```mermaid
graph TD
    GitHubWorkflowIOS["GitHubWorkflowIOS [.github/workflows/mobile-ios-release.yml]"] --> Fastfile["Fastfile [mobile/fastlane/Fastfile]"]
    Fastfile --> AppConfigIOS["AppConfigIOS [mobile/app.json]"]
    
    GitHubWorkflowAndroid["GitHubWorkflowAndroid [.github/workflows/mobile-android-release.yml]"] --> PrepareAndroidReleaseScript["PrepareAndroidReleaseScript [mobile/scripts/prepare-android-release.mjs]"]
    PrepareAndroidReleaseScript --> AppConfigAndroid["AppConfigAndroid [mobile/app.json]"]
    GitHubWorkflowAndroid --> StorePresenceModule["StorePresenceModule [mobile/modules/orca-play-store-presence]"]

    subgraph "ConfigurationAndModules"
        AppConfigIOS
        AppConfigAndroid
        StorePresenceModule
    end
```
Sources: [mobile/app.json:1-161](), [mobile/fastlane/Fastfile:1-35](), [mobile/scripts/prepare-android-release.mjs](), [mobile/modules/orca-play-store-presence/android/src/main/java/expo/modules/orcaplaystorepresence/OrcaPlayStorePresenceModule.kt]().

---

## Related Child Pages

- [Mobile Transport & Pairing](#10.1)
- [Mobile Terminal & UI](#10.2)
- [Mobile Source Control & Tasks](#10.3)

Sources: [mobile/app.json:1-161](), [mobile/fastlane/Fastfile:1-35]().

---

