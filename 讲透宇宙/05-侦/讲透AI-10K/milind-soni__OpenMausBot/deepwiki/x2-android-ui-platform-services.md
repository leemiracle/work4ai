<!-- source: DeepWiki mcp.deepwiki.com · repo milind-soni/OpenMausBot · extra page Android UI & Platform Services · fetched 2026-11-19 -->

# Android UI & Platform Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [companion/README.md](companion/README.md)
- [companion/package.json](companion/package.json)
- [companion/src/control.ts](companion/src/control.ts)
- [companion/src/devices.ts](companion/src/devices.ts)
- [companion/src/index.ts](companion/src/index.ts)
- [companion/src/json-scrub.ts](companion/src/json-scrub.ts)
- [companion/src/listener.ts](companion/src/listener.ts)
- [companion/src/mdns.ts](companion/src/mdns.ts)
- [companion/src/proxy.ts](companion/src/proxy.ts)
- [companion/src/routes.ts](companion/src/routes.ts)
- [companion/src/state.ts](companion/src/state.ts)
- [companion/src/wire.ts](companion/src/wire.ts)
- [companion/test/control.test.ts](companion/test/control.test.ts)
- [companion/test/devices.test.ts](companion/test/devices.test.ts)
- [companion/test/json-scrub.test.ts](companion/test/json-scrub.test.ts)
- [companion/test/large-json.test.ts](companion/test/large-json.test.ts)
- [companion/test/listener.test.ts](companion/test/listener.test.ts)
- [companion/test/mdns.test.ts](companion/test/mdns.test.ts)
- [companion/test/ports.test.ts](companion/test/ports.test.ts)
- [companion/test/proxy-response.test.ts](companion/test/proxy-response.test.ts)
- [companion/test/proxy.test.ts](companion/test/proxy.test.ts)
- [companion/test/relay-auth.test.ts](companion/test/relay-auth.test.ts)
- [companion/test/routes.test.ts](companion/test/routes.test.ts)
- [companion/test/upstream-failure.test.ts](companion/test/upstream-failure.test.ts)
- [companion/test/wire.test.ts](companion/test/wire.test.ts)
- [electron/companion.mjs](electron/companion.mjs)
- [scripts/smoke-phone-relay-auth.cjs](scripts/smoke-phone-relay-auth.cjs)
- [server/bot-avatar.test.ts](server/bot-avatar.test.ts)
- [server/bot-profile.test.ts](server/bot-profile.test.ts)
- [server/bot-profile.ts](server/bot-profile.ts)
- [server/request-auth.test.ts](server/request-auth.test.ts)
- [server/request-auth.ts](server/request-auth.ts)
- [shared/bot-avatar.ts](shared/bot-avatar.ts)
- [src/components/Avatar.test.ts](src/components/Avatar.test.ts)
- [src/components/Avatar.tsx](src/components/Avatar.tsx)
- [src/components/BotProfileAvatarCard.test.ts](src/components/BotProfileAvatarCard.test.ts)
- [src/components/BotProfileAvatarCard.tsx](src/components/BotProfileAvatarCard.tsx)
- [src/components/PhoneSetupFlow.tsx](src/components/PhoneSetupFlow.tsx)
- [src/components/PhoneSetupSignInRoutes.tsx](src/components/PhoneSetupSignInRoutes.tsx)
- [src/lib/companion-pairing.test.ts](src/lib/companion-pairing.test.ts)
- [src/lib/companion-pairing.ts](src/lib/companion-pairing.ts)
- [src/lib/mascot.test.ts](src/lib/mascot.test.ts)
- [src/lib/mascot.ts](src/lib/mascot.ts)
- [src/lib/phone-setup.test.ts](src/lib/phone-setup.test.ts)
- [src/lib/phone-setup.ts](src/lib/phone-setup.ts)

</details>



## Purpose and Scope
This page details the Jetpack Compose user interface and underlying platform services of the Android companion app (`android/app/`). It covers screen implementations (`ChatScreen`, `RosterScreen`, `RootScreen`), message rendering and transcript policies, local network NSD discovery, local notification management, secure token storage (`KeystoreTokenStore`), and background linger / always-on services.

---

## Core Compose Screens & Navigation Architecture

The Android UI is built with Jetpack Compose and structured around the app states maintained by `Session` `[android/app/src/main/kotlin/com/openmausbot/companion/OpenMausApp.kt:37-87]()`. `CompanionRoot` acts as the top-level dispatcher that evaluates onboarding status, pairing states, and deep-link routing via `OnboardingRouter` `[android/app/src/main/kotlin/com/openmausbot/companion/ui/RootScreen.kt:60-97]()`.

Title: Android Navigation Dispatcher Flow
```mermaid
graph TD
    Root["CompanionRoot"] -->|Unpaired| UnpairedHome["Unpaired Home / Welcome"]
    Root -->|Pairing Requested| Pairing["PairingScreen"]
    Root -->|Paired| Navigator["CompanionNavigator"]
    Navigator --> Roster["RosterScreen"]
    Navigator --> Chat["ChatScreen"]
    Chat --> AgentSheet["AgentProfileSheet"]

    style Root fill:none,stroke:#000,stroke-width:2px
    style Navigator fill:none,stroke:#000,stroke-width:2px
    style Roster fill:none,stroke:#000,stroke-width:2px
    style Chat fill:none,stroke:#000,stroke-width:2px
```

* `CompanionRoot`: Coordinates authentication, permission prompts, and navigation routing `[android/app/src/main/kotlin/com/openmausbot/companion/ui/RootScreen.kt:60-97]()`.
* `RosterScreen`: Renders groups, bots, unread counts, and updates following the Messages-style layout pattern `[android/app/src/main/kotlin/com/openmausbot/companion/ui/RosterScreen.kt:101-115]()`.
* `ChatScreen`: Displays conversation transcripts, tool execution cards, option selections, and the bottom message composer `[android/app/src/main/kotlin/com/openmausbot/companion/ui/ChatScreen.kt:134-146]()`.
* `AgentProfileSheet`: Provides access to agent models, profile settings, and voice configurations without exposing raw provider secrets `[android/app/src/main/kotlin/com/openmausbot/companion/ui/AgentProfileSheet.kt:94-115]()`.

Sources: `android/app/src/main/kotlin/com/openmausbot/companion/ui/RootScreen.kt:60-97`(), `android/app/src/main/kotlin/com/openmausbot/companion/ui/RosterScreen.kt:101-115`(), `android/app/src/main/kotlin/com/openmausbot/companion/ui/ChatScreen.kt:134-146`(), `android/app/src/main/kotlin/com/openmausbot/companion/ui/AgentProfileSheet.kt:94-115`()

---

## Transcript Rendering, Markdown & Policy

Message transcripts are structured via helper modules that determine grouping, time gaps, and message run boundaries. `TranscriptLayout` evaluates whether messages start a new chronological stretch or conclude a message run for visual bubble tails `[android/app/src/main/kotlin/com/openmausbot/companion/ui/ChatPolicy.kt:81-132]()`.

`MessageRow` handles individual transcript entries supporting long-press context menus, clipboard actions, inline edit states, and markdown/attachment content rendering `[android/app/src/main/kotlin/com/openmausbot/companion/ui/MessageRow.kt:106-144]()`. `ThreadResolution` evaluates cold-start thread states against hydrated fleet records to prevent premature UI redirection when handling notification intents or restored navigation stacks `[android/app/src/main/kotlin/com/openmausbot/companion/ui/ChatPolicy.kt:38-78]()`.

Sources: `android/app/src/main/kotlin/com/openmausbot/companion/ui/ChatPolicy.kt:38-132`(), `android/app/src/main/kotlin/com/openmausbot/companion/ui/MessageRow.kt:106-144`()

---

## Platform Discovery (NSD & Multicast)

Local network discovery utilizes Android's `NsdManager` to search for `_openmausbot._tcp` services. `browseDiscoveryFlow` manages asynchronous discovery callbacks, service resolutions, and multicast locks `[android/app/src/main/kotlin/com/openmausbot/companion/discovery/NsdDiscovery.kt:137-157]()`.

Title: NSD Discovery Flow
```mermaid
graph TD
    FlowStart["browseDiscoveryFlow"] --> Acquire["acquireMulticastLock"]
    Acquire --> StartBrowse["NsdManager.discoverServices"]
    StartBrowse --> ServiceFound["onServiceFound"]
    ServiceFound --> Resolve["NsdManager.resolveService"]
    Resolve --> CheckResolve{"Resolved Successfully?"}
    CheckResolve -->|Yes| EmitService["DiscoveredService added to Flow"]
    CheckResolve -->|No/Retry| ResolveRetry["ResolveRetry Max Attempts: 2"]
    ResolveRetry --> Resolve

    style FlowStart fill:none,stroke:#000,stroke-width:2px
    style Acquire fill:none,stroke:#000,stroke-width:2px
    style StartBrowse fill:none,stroke:#000,stroke-width:2px
    style Resolve fill:none,stroke:#000,stroke-width:2px
```

* `DiscoveredService`: Represents a discovered host endpoint with validated IP address and port mappings `[android/app/src/main/kotlin/com/openmausbot/companion/discovery/NsdDiscovery.kt:22-28]()`.
* `DiscoveryRetry`: Implements bounded retry logic (up to 3 attempts with incremental backoff) for transient recovery failures like `FAILURE_MAX_LIMIT` `[android/app/src/main/kotlin/com/openmausbot/companion/discovery/NsdDiscovery.kt:75-89]()`.
* `MulticastLockHandle`: Manages `WifiManager.MulticastLock` states idempotently during active browsing loops `[android/app/src/main/kotlin/com/openmausbot/companion/discovery/NsdDiscovery.kt:114-129]()`.

Sources: `android/app/src/main/kotlin/com/openmausbot/companion/discovery/NsdDiscovery.kt:22-129`(), `android/app/src/main/kotlin/com/openmausbot/companion/discovery/NsdDiscovery.kt:137-157`()

---

## Local Notifications & Deep Links

Local notifications are managed via `LocalNotificationPoster`, conforming to the `NotificationSink` interface without relying on external push networks like FCM `[android/app/src/main/kotlin/com/openmausbot/companion/notifications/LocalNotificationPoster.kt:17-25]()`.

* **Notification Channels**: Sets up high-importance channels (`channel_blocking`, `channel_done`) while preserving user-customized sound and vibration settings during channel updates `[android/app/src/main/kotlin/com/openmausbot/companion/notifications/LocalNotificationPoster.kt:88-142]()`.
* **Intents & Taps**: `NotificationIntents` constructs `PendingIntent` instances containing both `botId` and `threadId` parameters, routing user taps directly to the exact task in `MainActivity` `[android/app/src/main/kotlin/com/openmausbot/companion/notifications/LocalNotificationPoster.kt:33-44]()`.
* **Trampolines**: Dedicated components (`PairingLinkActivity`, `ShareReceiveActivity`) isolate inbound sharing and pairing URIs from the main task stack, avoiding credential leakage in task histories `[android/app/src/main/AndroidManifest.xml:113-143]()`.

Sources: `android/app/src/main/kotlin/com/openmausbot/companion/notifications/LocalNotificationPoster.kt:17-142`(), `android/app/src/main/AndroidManifest.xml:113-143`()

---

## Persistence & Keystore Token Store

Secure token management is handled via `KeystoreTokenStore`, wrapping Android's Jetpack Security / EncryptedSharedPreferences mechanisms to persist authentication secrets and session tokens `[android/app/src/main/kotlin/com/openmausbot/companion/OpenMausApp.kt:78]()`. 

Settings and onboarding state are managed via distinct preferences classes (`OnboardingPreferences`, `AlwaysOnPreferences`, `DataStoreConnectionStore`), decoupling local configuration from sensitive credential storage `[android/app/src/main/kotlin/com/openmausbot/companion/OpenMausApp.kt:77-79]()`.

Sources: `android/app/src/main/kotlin/com/openmausbot/companion/OpenMausApp.kt:77-79`(), `android/app/src/main/kotlin/com/openmausbot/companion/storage/KeystoreTokenStore.kt`()

---

## Always-On & Linger Services

Background connectivity and process lifecycle management coordinate through `OpenMausApp` and `SessionLingerController` `[android/app/src/main/kotlin/com/openmausbot/companion/OpenMausApp.kt:33-123]()`.

Title: Always-On Service Lifecycle
```mermaid
graph TD
    AppCreate["OpenMausApp.onCreate"] --> InitSession["Initialize Session & KeystoreTokenStore"]
    InitSession --> InstallLinger["installSessionLinger via ProcessLifecycleOwner"]
    InstallLinger --> CheckAlwaysOn["AlwaysOnPreferences.enabled"]
    CheckAlwaysOn -->|Enabled| StartService["AlwaysOnConnectionService.start"]
    CheckAlwaysOn -->|Disabled| StandardLinger["Lifecycle Linger Only"]

    style AppCreate fill:none,stroke:#000,stroke-width:2px
    style InstallLinger fill:none,stroke:#000,stroke-width:2px
    style StartService fill:none,stroke:#000,stroke-width:2px
```

* `OpenMausApp`: Acts as the application entry point, owning the long-lived `Session`, `LocalNotificationPoster`, and `NsdDiscovery` instances `[android/app/src/main/kotlin/com/openmausbot/companion/OpenMausApp.kt:33-44]()`.
* `SessionLingerController`: Bridges `ProcessLifecycleOwner` state transitions to maintain active socket connections during brief background transitions without immediately dropping turns `[android/app/src/main/kotlin/com/openmausbot/companion/OpenMausApp.kt:106-112]()`.
* `AlwaysOnConnectionService`: Provides an optional foreground service (`FOREGROUND_SERVICE_CONNECTED_DEVICE`) to keep the companion connection alive indefinitely when enabled in settings `[android/app/src/main/AndroidManifest.xml:10-18]`, `[android/app/src/main/kotlin/com/openmausbot/companion/OpenMausApp.kt:120-122]()`.

Sources: `android/app/src/main/kotlin/com/openmausbot/companion/OpenMausApp.kt:33-123`(), `android/app/src/main/AndroidManifest.xml:10-18`()

---

