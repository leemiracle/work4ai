<!-- source: DeepWiki mcp.deepwiki.com · repo stablyai/orca · page 10 Mobile Companion App · fetched 2026-11-16 -->

# Mobile Companion App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/mobile-android-release.yml](.github/workflows/mobile-android-release.yml)
- [.github/workflows/mobile-ios-release.yml](.github/workflows/mobile-ios-release.yml)
- [.github/workflows/mobile.yml](.github/workflows/mobile.yml)
- [config/max-lines-baseline.txt](config/max-lines-baseline.txt)
- [config/mobile-ci.vitest.config.mjs](config/mobile-ci.vitest.config.mjs)
- [config/scripts/bump-android-apk-download-version.mjs](config/scripts/bump-android-apk-download-version.mjs)
- [config/scripts/bump-android-apk-download-version.test.mjs](config/scripts/bump-android-apk-download-version.test.mjs)
- [config/scripts/mobile-release-check-scope.test.mjs](config/scripts/mobile-release-check-scope.test.mjs)
- [config/scripts/mobile-test-change-scope.mjs](config/scripts/mobile-test-change-scope.mjs)
- [config/scripts/mobile-test-change-scope.test.mjs](config/scripts/mobile-test-change-scope.test.mjs)
- [config/scripts/mobile-typecheck-cache.test.mjs](config/scripts/mobile-typecheck-cache.test.mjs)
- [config/scripts/script-module-dependencies.test.mjs](config/scripts/script-module-dependencies.test.mjs)
- [mobile/.gitignore](mobile/.gitignore)
- [mobile/.oxlintrc.json](mobile/.oxlintrc.json)
- [mobile/Gemfile](mobile/Gemfile)
- [mobile/Gemfile.lock](mobile/Gemfile.lock)
- [mobile/app.json](mobile/app.json)
- [mobile/app/h/[hostId]/index.tsx](mobile/app/h/[hostId]/index.tsx)
- [mobile/app/h/[hostId]/tasks.tsx](mobile/app/h/[hostId]/tasks.tsx)
- [mobile/app/index.tsx](mobile/app/index.tsx)
- [mobile/fastlane/Appfile](mobile/fastlane/Appfile)
- [mobile/fastlane/Fastfile](mobile/fastlane/Fastfile)
- [mobile/fastlane/fastfile_testflight_arguments_test.rb](mobile/fastlane/fastfile_testflight_arguments_test.rb)
- [mobile/fastlane/ios_release_version.rb](mobile/fastlane/ios_release_version.rb)
- [mobile/fastlane/ios_release_version_test.rb](mobile/fastlane/ios_release_version_test.rb)
- [mobile/scripts/check-tests-typecheck-incremental-cache.test.ts](mobile/scripts/check-tests-typecheck-incremental-cache.test.ts)
- [mobile/scripts/check-tests-typecheck-ratchet.mjs](mobile/scripts/check-tests-typecheck-ratchet.mjs)
- [mobile/scripts/mobile-typecheck-compiler.mjs](mobile/scripts/mobile-typecheck-compiler.mjs)
- [mobile/scripts/prepare-android-release.mjs](mobile/scripts/prepare-android-release.mjs)
- [mobile/scripts/typecheck-mobile.mjs](mobile/scripts/typecheck-mobile.mjs)
- [mobile/src/accounts/mobile-accounts-route.test.ts](mobile/src/accounts/mobile-accounts-route.test.ts)
- [mobile/src/cache/home-snapshot-cache.ts](mobile/src/cache/home-snapshot-cache.ts)
- [mobile/src/components/MobileHostCard.test.ts](mobile/src/components/MobileHostCard.test.ts)
- [mobile/src/components/MobileHostCard.tsx](mobile/src/components/MobileHostCard.tsx)
- [mobile/src/components/MobileSearchField.tsx](mobile/src/components/MobileSearchField.tsx)
- [mobile/src/components/MobileWorkspaceNameInput.tsx](mobile/src/components/MobileWorkspaceNameInput.tsx)
- [mobile/src/mobile-release/prepare-android-release-script.test.ts](mobile/src/mobile-release/prepare-android-release-script.test.ts)
- [mobile/src/navigation/host-stack-navigation.test.ts](mobile/src/navigation/host-stack-navigation.test.ts)
- [mobile/src/navigation/host-stack-navigation.ts](mobile/src/navigation/host-stack-navigation.ts)
- [mobile/src/navigation/use-open-host-stack-route.ts](mobile/src/navigation/use-open-host-stack-route.ts)
- [mobile/src/notifications/notification-route-coordination.test.ts](mobile/src/notifications/notification-route-coordination.test.ts)
- [mobile/src/session/mobile-file-preview-lifecycle.test.ts](mobile/src/session/mobile-file-preview-lifecycle.test.ts)
- [mobile/src/session/mobile-markdown-disk-fallback.test.ts](mobile/src/session/mobile-markdown-disk-fallback.test.ts)
- [mobile/src/session/mobile-markdown-document-lifetime.test.ts](mobile/src/session/mobile-markdown-document-lifetime.test.ts)
- [mobile/src/session/mobile-markdown-reader-status.test.ts](mobile/src/session/mobile-markdown-reader-status.test.ts)
- [mobile/src/session/mobile-markdown-reader-status.ts](mobile/src/session/mobile-markdown-reader-status.ts)
- [mobile/src/session/mobile-session-route.test.ts](mobile/src/session/mobile-session-route.test.ts)
- [mobile/src/session/mobile-session-route.ts](mobile/src/session/mobile-session-route.ts)
- [mobile/src/session/opened-mobile-session-tab.test.ts](mobile/src/session/opened-mobile-session-tab.test.ts)
- [mobile/src/session/opened-mobile-session-tab.ts](mobile/src/session/opened-mobile-session-tab.ts)
- [mobile/src/session/session-read-reply-schema.ts](mobile/src/session/session-read-reply-schema.ts)
- [mobile/src/session/use-mobile-session-close-actions.ts](mobile/src/session/use-mobile-session-close-actions.ts)
- [mobile/src/session/use-mobile-session-document-readers.test.ts](mobile/src/session/use-mobile-session-document-readers.test.ts)
- [mobile/src/session/use-mobile-session-document-readers.ts](mobile/src/session/use-mobile-session-document-readers.ts)
- [mobile/src/session/use-mobile-session-tab-application.ts](mobile/src/session/use-mobile-session-tab-application.ts)
- [mobile/src/session/use-mobile-session-tab-switching.ts](mobile/src/session/use-mobile-session-tab-switching.ts)
- [mobile/src/session/use-mobile-session-terminal-list.ts](mobile/src/session/use-mobile-session-terminal-list.ts)
- [mobile/src/session/use-mobile-session-terminal-stream-display.ts](mobile/src/session/use-mobile-session-terminal-stream-display.ts)
- [mobile/src/session/use-mobile-session-terminal-subscription.test.tsx](mobile/src/session/use-mobile-session-terminal-subscription.test.tsx)
- [mobile/src/session/use-open-mobile-session.ts](mobile/src/session/use-open-mobile-session.ts)
- [mobile/src/stats/home-stats-total.test.ts](mobile/src/stats/home-stats-total.test.ts)
- [mobile/src/stats/home-stats-total.ts](mobile/src/stats/home-stats-total.ts)
- [mobile/src/tasks/github-project-repo-match-dedupe.test.ts](mobile/src/tasks/github-project-repo-match-dedupe.test.ts)
- [mobile/src/tasks/github-project-repo-match.test.ts](mobile/src/tasks/github-project-repo-match.test.ts)
- [mobile/src/tasks/github-project-repo-match.ts](mobile/src/tasks/github-project-repo-match.ts)
- [mobile/src/tasks/host-repo-list.test.ts](mobile/src/tasks/host-repo-list.test.ts)
- [mobile/src/tasks/host-repo-list.ts](mobile/src/tasks/host-repo-list.ts)
- [mobile/src/tasks/hosted-repo-selection.test.ts](mobile/src/tasks/hosted-repo-selection.test.ts)
- [mobile/src/tasks/hosted-repo-selection.ts](mobile/src/tasks/hosted-repo-selection.ts)
- [mobile/src/tasks/mobile-task-navigation.ts](mobile/src/tasks/mobile-task-navigation.ts)
- [mobile/src/tasks/use-host-repo-list.test.tsx](mobile/src/tasks/use-host-repo-list.test.tsx)
- [mobile/src/tasks/use-host-repo-list.ts](mobile/src/tasks/use-host-repo-list.ts)
- [mobile/src/tasks/use-open-mobile-tasks.ts](mobile/src/tasks/use-open-mobile-tasks.ts)
- [mobile/src/terminal/terminal-text-input-normalization.test.ts](mobile/src/terminal/terminal-text-input-normalization.test.ts)
- [mobile/src/terminal/terminal-text-input-normalization.ts](mobile/src/terminal/terminal-text-input-normalization.ts)
- [mobile/src/test-support/rpc-recording/compiled-operation-module.test.ts](mobile/src/test-support/rpc-recording/compiled-operation-module.test.ts)
- [mobile/src/test-support/rpc-recording/compiled-operation-module.ts](mobile/src/test-support/rpc-recording/compiled-operation-module.ts)
- [mobile/src/test-support/rpc-recording/golden-value-pool-serialization.test.ts](mobile/src/test-support/rpc-recording/golden-value-pool-serialization.test.ts)
- [mobile/src/transport/host-connect-refetch-gate.test.ts](mobile/src/transport/host-connect-refetch-gate.test.ts)
- [mobile/src/transport/host-connect-refetch-gate.ts](mobile/src/transport/host-connect-refetch-gate.ts)
- [mobile/src/transport/host-edit-navigation.test.ts](mobile/src/transport/host-edit-navigation.test.ts)
- [mobile/src/transport/host-edit-navigation.ts](mobile/src/transport/host-edit-navigation.ts)
- [mobile/src/transport/rpc-client-delivery-ambiguity.test.ts](mobile/src/transport/rpc-client-delivery-ambiguity.test.ts)
- [mobile/src/transport/rpc-delivery-ambiguity.ts](mobile/src/transport/rpc-delivery-ambiguity.ts)
- [mobile/src/transport/use-open-mobile-host-edit.ts](mobile/src/transport/use-open-mobile-host-edit.ts)
- [mobile/src/worktree/home-host-worktree-fetch.test.ts](mobile/src/worktree/home-host-worktree-fetch.test.ts)
- [mobile/src/worktree/home-host-worktree-fetch.ts](mobile/src/worktree/home-host-worktree-fetch.ts)
- [mobile/src/worktree/home-worktree-info.test.ts](mobile/src/worktree/home-worktree-info.test.ts)
- [mobile/src/worktree/home-worktree-info.ts](mobile/src/worktree/home-worktree-info.ts)
- [mobile/tsconfig.json](mobile/tsconfig.json)

</details>



The **Mobile Companion App** is a React Native (Expo) application located in `mobile/` [mobile/app.json:1-10]() that serves as a mobile "second screen" and control plane for the Orca desktop environment. It enables real-time monitoring and interaction with AI agents, worktrees, and terminals on desktop hosts via an authenticated WebSocket/RPC connection.

For detailed implementations, refer to the child pages:
- **[Mobile Transport & Pairing](#10.1)** — WebSocket/RPC transport, QR/deep-link pairing, authorization grants, and credential storage.
- **[Mobile Terminal & UI](#10.2)** — TerminalWebView/xterm bridge, session screens, streaming subscription protocol, settings, and notifications.
- **[Mobile Source Control & Tasks](#10.3)** — Mobile source control surfaces, diff review workflows, and task provider integrations (GitHub, Linear, Jira).

---

## Architecture Overview

The mobile application acts as an RPC client communicating with the desktop main process runtime server, handling deep-link URLs, push notifications, and local storage preferences. The core application entry point is `mobile/app/index.tsx` [mobile/app/index.tsx:1-3](), which renders the `MobileHomeScreen`. Navigation within the app, including host-specific screens like `HostListScreen` [mobile/app/h/[hostId]/index.tsx:22-59]() and `MobileTasksRoute` [mobile/app/h/[hostId]/tasks.tsx:15-49](), is managed by `expo-router`.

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
Sources: [mobile/app/index.tsx:1-3](), [mobile/app/h/[hostId]/index.tsx:22-59](), [mobile/app/h/[hostId]/tasks.tsx:15-49](), [mobile/src/mobile-web-shell/MobileWebShellScreen.tsx](), [mobile/src/host-screen/HostScreen.tsx](), [mobile/src/tasks/MobileTasksScreen.tsx]().

---

## Core Subsystems

### 1. Transport & Pairing

The app handles secure host onboarding via QR code scanning or deep-link uniform resource locators (`orca://pair?...`). Once a pairing offer is confirmed, the client establishes a persistent connection. The `MobileHostCard` component [mobile/src/components/MobileHostCard.tsx:13-41]() displays the connection status and provides actions for paired hosts.

For detailed pairing flow logic, QR code deep-linking, authorization grant handling, and host registry storage, see **[Mobile Transport & Pairing](#10.1)**.

Sources: [mobile/src/components/MobileHostCard.tsx:13-41]().

---

### 2. Terminal Streaming & UI

Terminal sessions are rendered via web-based terminal bridges supporting custom font scales, auto-restore fit timers, and terminal autocomplete preferences. The `TerminalWebView.tsx` file is explicitly configured in `mobile/.oxlintrc.json` to allow a higher line count due to its complexity [mobile/.oxlintrc.json:21-25]().

For comprehensive coverage of the terminal streaming protocol, `TerminalWebView`, viewport refitting, and notification channels, see **[Mobile Terminal & UI](#10.2)**.

Sources: [mobile/.oxlintrc.json:21-25]().

---

### 3. Source Control & Tasks

The mobile app surfaces source control diff review screens and integrates with remote task trackers to give developers full visibility into active work items while away from their primary workstations. The `MobileTasksRoute` [mobile/app/h/[hostId]/tasks.tsx:15-49]() handles navigation to task-related screens, potentially rendering a `MobileWebShellScreen` or a native `MobileTasksScreen`.

For full details on diff navigation and task provider integrations, see **[Mobile Source Control & Tasks](#10.3)**.

Sources: [mobile/app/h/[hostId]/tasks.tsx:15-49]().

---

## Release Pipeline & CI/CD

The mobile application utilizes Fastlane and GitHub Actions to automate multi-platform builds and releases. The `mobile` directory's `pnpm-lock.yaml` and `src/shared` dependencies are critical for CI checks [mobile/.github/workflows/mobile.yml:10-17]().

### iOS and Android Release Workflows

- **iOS Releases:** Managed via `.github/workflows/mobile-ios-release.yml` [mobile/.github/workflows/mobile-ios-release.yml:1-33]() and Fastlane [mobile/fastlane/Fastfile:1-35](). It provisions distribution certificates in an ephemeral keychain [mobile/.github/workflows/mobile-ios-release.yml:112-142](), builds the workspace via Xcode, and uploads the binary to TestFlight [mobile/.github/workflows/mobile-ios-release.yml:155-158]() with closed-train validation guards [mobile/fastlane/Fastfile:86-120]().
- **Android Releases:** Managed via `.github/workflows/mobile-android-release.yml` [mobile/.github/workflows/mobile-android-release.yml:1-35](), executing Gradle build tasks (`assembleRelease`) [mobile/.github/workflows/mobile-android-release.yml:89-91]() and publishing APK artifacts to GitHub Releases [mobile/.github/workflows/mobile-android-release.yml:145-158](). Both iOS and Android builds can be configured to mount either native screens or a web page delivered over-the-air via the `EXPO_PUBLIC_MOBILE_SHELL` environment variable [mobile/.github/workflows/mobile-ios-release.yml:153-154](), [mobile/.github/workflows/mobile-android-release.yml:85-86]().

### Diagram 2: Release Pipeline Code Entities

```mermaid
graph TD
    GitHubWorkflowIOS["Mobile iOS Release Workflow [.github/workflows/mobile-ios-release.yml]"] --> Fastfile["Fastlane Fastfile [mobile/fastlane/Fastfile]"]
    Fastfile --> IosReleaseVersion["IosReleaseVersion [mobile/fastlane/ios_release_version.rb]"]
    Fastfile --> AppConfigIOS["app.json [mobile/app.json]"]
    
    GitHubWorkflowAndroid["Mobile Android Release Workflow [.github/workflows/mobile-android-release.yml]"] --> PrepareAndroidReleaseScript["prepare-android-release.mjs [mobile/scripts/prepare-android-release.mjs]"]
    PrepareAndroidReleaseScript --> AppConfigAndroid["app.json [mobile/app.json]"]
    GitHubWorkflowAndroid --> GradleBuild["Gradle Build (android/app/build.gradle)"]

    subgraph "Mobile App Configuration"
        AppConfigIOS
        AppConfigAndroid
    end
```
Sources: [mobile/.github/workflows/mobile-ios-release.yml:1-33](), [mobile/fastlane/Fastfile:1-35](), [mobile/fastlane/ios_release_version.rb](), [mobile/app.json:1-119](), [mobile/.github/workflows/mobile-android-release.yml:1-35](), [mobile/scripts/prepare-android-release.mjs]().

---

## Related Child Pages

- [Mobile Transport & Pairing](#10.1)
- [Mobile Terminal & UI](#10.2)
- [Mobile Source Control & Tasks](#10.3)

Sources: [mobile/app.json:1-119](), [mobile/.github/workflows/mobile-ios-release.yml:1-169](), [mobile/.github/workflows/mobile-android-release.yml:1-171](), [mobile/fastlane/Fastfile:1-166]().

---

