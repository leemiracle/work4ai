<!-- source: DeepWiki mcp.deepwiki.com · repo block/buzz · page 5 Mobile Application (Flutter) · fetched 2026-11-19 -->

# Mobile Application (Flutter)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/src/features/channels/lib/channelMemberAdmission.test.mjs](desktop/src/features/channels/lib/channelMemberAdmission.test.mjs)
- [desktop/src/features/channels/lib/channelMemberAdmission.ts](desktop/src/features/channels/lib/channelMemberAdmission.ts)
- [mobile/README.md](mobile/README.md)
- [mobile/android/.gitignore](mobile/android/.gitignore)
- [mobile/android/app/build.gradle.kts](mobile/android/app/build.gradle.kts)
- [mobile/android/app/src/main/AndroidManifest.xml](mobile/android/app/src/main/AndroidManifest.xml)
- [mobile/android/app/src/main/kotlin/xyz/block/buzz/mobile/MainActivity.kt](mobile/android/app/src/main/kotlin/xyz/block/buzz/mobile/MainActivity.kt)
- [mobile/ios/.gitignore](mobile/ios/.gitignore)
- [mobile/ios/Flutter/Debug.xcconfig](mobile/ios/Flutter/Debug.xcconfig)
- [mobile/ios/Flutter/Release.xcconfig](mobile/ios/Flutter/Release.xcconfig)
- [mobile/ios/Runner/Info.plist](mobile/ios/Runner/Info.plist)
- [mobile/lib/app.dart](mobile/lib/app.dart)
- [mobile/lib/features/channels/channel.dart](mobile/lib/features/channels/channel.dart)
- [mobile/lib/features/channels/channel_directory.dart](mobile/lib/features/channels/channel_directory.dart)
- [mobile/lib/features/channels/channel_snapshot.dart](mobile/lib/features/channels/channel_snapshot.dart)
- [mobile/lib/features/channels/channel_typing_provider.dart](mobile/lib/features/channels/channel_typing_provider.dart)
- [mobile/lib/features/channels/channels_page/community_switcher.dart](mobile/lib/features/channels/channels_page/community_switcher.dart)
- [mobile/lib/features/channels/channels_provider.dart](mobile/lib/features/channels/channels_provider.dart)
- [mobile/lib/features/channels/channels_provider_lifecycle.dart](mobile/lib/features/channels/channels_provider_lifecycle.dart)
- [mobile/lib/features/settings/settings_page.dart](mobile/lib/features/settings/settings_page.dart)
- [mobile/lib/features/settings/settings_page/notifications_section.dart](mobile/lib/features/settings/settings_page/notifications_section.dart)
- [mobile/lib/main.dart](mobile/lib/main.dart)
- [mobile/lib/shared/channels/channel_list_snapshot.dart](mobile/lib/shared/channels/channel_list_snapshot.dart)
- [mobile/lib/shared/community/community_provider.dart](mobile/lib/shared/community/community_provider.dart)
- [mobile/lib/shared/push/push_setup_recovery.dart](mobile/lib/shared/push/push_setup_recovery.dart)
- [mobile/lib/shared/push/push_subscription_provider.dart](mobile/lib/shared/push/push_subscription_provider.dart)
- [mobile/lib/shared/relay/nostr_models.dart](mobile/lib/shared/relay/nostr_models.dart)
- [mobile/lib/shared/relay/relay_session.dart](mobile/lib/shared/relay/relay_session.dart)
- [mobile/test/features/channels/channel_messages_journey_test.dart](mobile/test/features/channels/channel_messages_journey_test.dart)
- [mobile/test/features/channels/channel_test.dart](mobile/test/features/channels/channel_test.dart)
- [mobile/test/features/channels/channels_page_test/unread_readiness_tests.dart](mobile/test/features/channels/channels_page_test/unread_readiness_tests.dart)
- [mobile/test/features/channels/channels_provider_test.dart](mobile/test/features/channels/channels_provider_test.dart)
- [mobile/test/features/channels/channels_sync_journey_test.dart](mobile/test/features/channels/channels_sync_journey_test.dart)
- [mobile/test/features/settings/notification_recovery_test.dart](mobile/test/features/settings/notification_recovery_test.dart)
- [mobile/test/features/settings/settings_page_loading_test.dart](mobile/test/features/settings/settings_page_loading_test.dart)
- [mobile/test/features/settings/settings_page_test.dart](mobile/test/features/settings/settings_page_test.dart)
- [mobile/test/helpers/fake_relay.dart](mobile/test/helpers/fake_relay.dart)
- [mobile/test/shared/community/push_opt_out_url_test.dart](mobile/test/shared/community/push_opt_out_url_test.dart)
- [mobile/test/shared/push/push_root_isolation_test.dart](mobile/test/shared/push/push_root_isolation_test.dart)
- [mobile/test/shared/relay/relay_session_test.dart](mobile/test/shared/relay/relay_session_test.dart)
- [scripts/mobile-worktree-clean.sh](scripts/mobile-worktree-clean.sh)
- [scripts/mobile-worktree-overrides.sh](scripts/mobile-worktree-overrides.sh)
- [scripts/test-mobile-worktree-overrides.sh](scripts/test-mobile-worktree-overrides.sh)

</details>



The Buzz mobile application is a cross-platform client built with Flutter for iOS and Android. It implements a reactive architecture that treats the Nostr relay as the single source of truth, mirroring the capabilities of the desktop application while optimizing for mobile constraints like backgrounding, resource management, and push notifications.

This is a parent page providing a high-level overview of the Flutter application architecture, state management, and core surfaces. For deeper details, consult the child pages:
- [Mobile Channels & Messaging](#5.1)
- [Mobile Platform Integration & Settings](#5.2)

## Architecture & State Management

The application utilizes **Riverpod** (`hooks_riverpod`) for state management and dependency injection [mobile/lib/features/channels/channels_provider.dart:7-8](). The architecture is centered around a "Session" model where the UI reacts to streams of Nostr events delivered via a persistent WebSocket connection managed by `RelaySessionNotifier` [mobile/lib/shared/relay/relay_session.dart:81-140]().

### Relay Session Management
The `RelaySessionNotifier` manages the lifecycle of the connection to the Buzz relay [mobile/lib/shared/relay/relay_session.dart:81-140](). It handles NIP-42 authentication [mobile/lib/shared/relay/relay_session.dart:163-164](), automatic reconnection with exponential backoff [mobile/lib/shared/relay/relay_session.dart:107-108](), and event batching to prevent UI jank during high-traffic bursts [mobile/lib/shared/relay/relay_session.dart:109]().

*   **History Fetching**: Collects events until an `EOSE` is received for one-shot `REQ` commands [mobile/lib/shared/relay/relay_session.dart:31-40]().
*   **Live Subscriptions**: Maintains filters that are automatically re-connected upon network recovery, replaying missed events using a `since` filter [mobile/lib/shared/relay/relay_session.dart:42-59]().
*   **HTTP Bridge**: Provides `queryRelay()` to execute high-performance queries via the relay's HTTP POST endpoint (`/query`), which is used for large batch fetches like initial channel metadata [mobile/lib/shared/relay/relay_session.dart:173-180]().

### Data Flow Diagram

The following diagram illustrates how raw Nostr events flow from the network layer into typed Riverpod notifiers that drive UI widgets.

```mermaid
graph TD
    subgraph "Network Space"
        RelayServer["Relay Server (WebSocket/HTTP)"]
    end

    subgraph "Core Entity Space (mobile/lib/shared/relay/)"
        RelaySocket["RelaySocket"]
        RelaySession["RelaySessionNotifier"]
        NostrEvent["NostrEvent (NIP-01)"]
    end

    subgraph "Feature Space (mobile/lib/features/)"
        ChannelsNotifier["ChannelsNotifier"]
        ChannelMessagesNotifier["ChannelMessagesNotifier"]
        ReadStateNotifier["ReadStateNotifier"]
    end

    RelayServer <--> RelaySocket
    RelaySocket <--> RelaySession
    RelaySession -- "Raw JSON" --> NostrEvent
    NostrEvent -- "Kind:39000/39002" --> ChannelsNotifier
    NostrEvent -- "Kind:9/40002/45001" --> ChannelMessagesNotifier
    NostrEvent -- "Kind:30078" --> ReadStateNotifier
    
    ChannelsNotifier --> ChannelsPage["ChannelsPage (UI)"]
    ChannelMessagesNotifier --> ChannelDetailPage["ChannelDetailPage (UI)"]
    ReadStateNotifier --> UnreadBadge["UnreadBadge (UI)"]
```
Sources: [mobile/lib/shared/relay/relay_session.dart:81-140](), [mobile/lib/features/channels/channels_provider.dart:48-79](), [mobile/lib/shared/relay/nostr_models.dart:103-136]()

---

## Core Feature Areas

### Channels & Messaging
The messaging system identifies memberships via `kind:39002` and fetches channel metadata via `kind:39000` [mobile/lib/features/channels/channels_provider.dart:39-42](). `ChannelsNotifier` loads the user's conversation list and resolves participant names asynchronously [mobile/lib/features/channels/channels_provider.dart:48-79]().

For details on the channel list page, message timeline, threaded replies, compose bar, mentions, media upload, reactions, and read state management, see [Mobile Channels & Messaging](#5.1).

### Activity & Read State
The mobile app features an **Activity** inbox for tracking notifications, mentions, and agent activity. Read state is synchronized across devices using Nostr `kind:30078`, managed by `ReadStateNotifier` [mobile/lib/features/channels/channels_provider.dart:18]().

For details on settings, activity, search, home pages, native configurations (`Info.plist`, `AndroidManifest.xml`), deep links, and push notifications (`BuzzPushKit`), see [Mobile Platform Integration & Settings](#5.2).

### Message Sending Sequence

This diagram shows how UI components interact with providers to perform optimistic message publishing over the relay session.

```sequence
participant UI as ComposeBar
participant Prov as ChannelMessagesNotifier
participant Session as RelaySessionNotifier
participant Relay as Relay (NIP-01)

UI->>Prov: addLocalMessage(event)
Note over Prov: Update local state (Optimistic)
Prov->>Session: publishEvent(event)
Session->>Relay: ["EVENT", { ... }]
Relay-->>Session: ["OK", event_id, true, ""]
Session-->>Prov: Success
Note over Prov: _confirmLocalMessages(id)
```
Sources: [mobile/lib/shared/relay/relay_session.dart:81-140]()

---

## Code Organization

| Directory / File | Responsibility |
| :--- | :--- |
| `lib/features/channels` | Channel list, detail, and thread views [mobile/lib/features/channels/channels_provider.dart]() |
| `lib/features/activity` | Inbox management and notification tracking [mobile/lib/app.dart:17-19]() |
| `lib/shared/relay` | Nostr protocol implementation, WebSocket management, and `RelaySessionNotifier` [mobile/lib/shared/relay/relay_session.dart:81]() |
| `lib/shared/read_state` | Cross-device read state persistence [mobile/lib/features/channels/channels_provider.dart:18]() |
| `ios/Runner/Info.plist` | iOS permissions, URL schemes, and app group identifiers [mobile/ios/Runner/Info.plist:1-41]() |
| `android/app/src/main/AndroidManifest.xml` | Android permissions, activities, and intent filters |

Sources: [mobile/README.md:1-153](), [mobile/lib/app.dart:1-185]()

---

