<!-- source: DeepWiki mcp.deepwiki.com · repo milind-soni/OpenMausBot · extra page iOS UI: Chat, Pairing & Views · fetched 2026-11-19 -->

# iOS UI: Chat, Pairing & Views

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

This page documents the native SwiftUI user interface layer of the OpenMausBot iOS companion app (`ios/App/`) [ios/README.md:1-116](). It covers the pairing and discovery workflow, chat transcripts and roster management, the desktop mascot avatar rendering system (`MausAvatar`), computer remote monitoring (`ComputerView`), settings, and Composio-backed `ConnectedAppsView`. All views bind to the portable `Session` and `CompanionState` managed by `CompanionCore` [ios/App/CompanionApp.swift:1-61]().

Sources: `ios/README.md`, `ios/App/CompanionApp.swift`

---

## Pairing & Discovery UI

The pairing experience (`PairingView.swift`) prioritizes QR code scanning while maintaining multi-transport discovery fallbacks (local Bonjour networking, manual IP address entry, and explicit token validation) [ios/App/PairingView.swift:1-183](). 

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserScansQR["User scans desktop QR code"]
        NearbyDiscovery["Browse local network for computers"]
        ManualInput["Type local IP address and code"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        PairingView["PairingView.swift"]
        Scanner["PairingScannerSheet"]
        Discovery["Discovery.swift"]
        Client["CompanionCore.Client"]
        Keychain["Keychain.swift"]
    end

    UserScansQR -->|triggers| PairingView
    PairingView --> Scanner
    Scanner -->|payload URL| PairingInviteParse["PairingInvite.parse"]
    PairingInviteParse --> Client
    
    NearbyDiscovery --> Discovery
    Discovery -->|discovers _openmausbot._tcp| PairingView
    
    ManualInput --> PairingView
    Client -->|stores token securely| Keychain
```
*Diagram 1: Natural language pairing interactions mapped to their concrete Swift implementations.*

Sources: `ios/App/PairingView.swift`, `ios/App/Discovery.swift`, `docs/ios-companion.md`

### Pairing Lifecycle Components
- **`PairingView`**: Manages top-level submission state (`CompanionPairingSubmissionState`), error banners, and the connection confirmation flow [ios/App/PairingView.swift:1-508]().
- **`PairingScannerSheet`**: Wraps native camera capture (`PairingScanner.swift`) to parse `PairingInvite` payloads via URL schemas [ios/App/PairingView.swift:80-88]().
- **`Discovery`**: Utilizes `NWBrowser` to locate `_openmausbot._tcp` Bonjour services on the local network when "Other ways to connect" is expanded [ios/App/PairingView.swift:73-78](), `[ios/README.md:1-97]().

Sources: `ios/App/PairingView.swift`, `ios/README.md`

---

## Chat Roster, Transcripts & Task Views

The messaging interface connects local state projections to streaming Server-Sent Events (SSE) from the harnessed computer [docs/ios-companion.md:1-75](). 

- **`ChatListView`**: Renders the active roster of bots and rooms, organizing them by desktop-synchronized sections and displaying unread badges, attention states, and working indicators [ios/README.md:1-104]().
- **`ChatView`**: Displays paged transcripts (`GET /api/threads/:threadId/messages`), tailed speech bubbles (`SpeechBubble.swift`), inline approval/question cards, and the message composer [docs/ios-companion.md:1-97](), `[ios/README.md:1-109]().
- **`TaskManagerView`**: Surfaces thread states, folders, and working queues, allowing batch deletion and thread switching local to the mobile client [ios/README.md:1-58]().

Sources: `docs/ios-companion.md`, `ios/README.md`

---

## Mascot & Avatar Rendering System

To maintain visual parity with the React desktop frontend, the iOS app implements an exact port of the mascot geometry, color palettes, and expression engine (`MausAvatar.swift`) [ios/App/MausAvatar.swift:1-625]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        BotMascotFace["Animated Bot Mascot Face"]
        CustomAvatarImage["Uploaded Custom Flat Avatar Image"]
        AvatarFallback["Missing or Corrupted Image Fallback"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        BotAvatarView["BotAvatarView.swift"]
        OutcomeResolver["resolveBotAvatarOutcome()"]
        MausAvatar["MausAvatar.swift"]
        FaceEngine["MausFaceEngine"]
        CanvasDraw["Canvas { context, size in ... }"]
    end

    BotMascotFace --> BotAvatarView
    CustomAvatarImage --> BotAvatarView
    AvatarFallback --> BotAvatarView

    BotAvatarView --> OutcomeResolver
    OutcomeResolver -->|gradientMascot| MausAvatar
    OutcomeResolver -->|flatImage| UIImageViewRepresentable["AnimatedAttachmentView"]

    MausAvatar --> FaceEngine
    FaceEngine --> CanvasDraw
```
*Diagram 2: Resolution flow mapping user-facing avatar modes to underlying rendering functions.*

Sources: `ios/App/MausAvatar.swift`, `ios/Sources/CompanionCore/BotAvatarRendering.swift`, `ios/Tests/CompanionCoreTests/BotAvatarRenderingTests.swift`

### Key Avatar Components
- **`MausPalette`**: Defines hex color mappings corresponding to `src/lib/mascot.ts` (e.g., `"green": "#009957"`, `"blue": "#377FE6"`) [ios/App/MausAvatar.swift:15-34]().
- **`MausFaceEngine`**: Manages expression pools, blinking rhythms, spring-loaded eye/mouth morphs, and body bobbing via a 30fps `TimelineView` and `Canvas` loop [ios/App/MausAvatar.swift:65-156]().
- **`resolveBotAvatarOutcome()`**: Pure logic function in `CompanionCore` determining whether to render a `flatImage` or a `gradientMascot` based on crop settings, attachment URLs, decoding success, and fetch failures [ios/Sources/CompanionCore/BotAvatarRendering.swift:1-73](), `[ios/Tests/CompanionCoreTests/BotAvatarRenderingTests.swift:1-82]().

Sources: `ios/App/MausAvatar.swift`, `ios/Sources/CompanionCore/BotAvatarRendering.swift`, `ios/Tests/CompanionCoreTests/BotAvatarRenderingTests.swift`

---

## Computer View & Remote Execution

`ComputerView.swift` provides an opt-in live view of a bot's remote execution environment (such as cloud boxes or local container VMs) [ios/README.md:1-111](). 

- **Screen Frame Stream**: Consumes live JPEG/PNG screen frames pushed from the harness computer via the companion tunnel.
- **Interaction Gate**: Enforces connection status verification before forwarding touch and tap interactions to the remote virtual display surface.

Sources: `docs/ios-companion.md`, `ios/README.md`

---

## Settings & Connected Apps

### `SettingsView`
`SettingsView.swift` acts as a status-first control panel exposing computer connection rows, notification authorization triggers, activity detail pickers, language selectors, and workspace thread management [ios/App/SettingsView.swift:1-511]().

Sources: `ios/App/SettingsView.swift`

### `ConnectedAppsView`
`ConnectedAppsView.swift` delivers an account-aware Composio connector inventory [ios/App/ConnectedAppsView.swift:1-213](). 
- **Credential Protection**: Provider keys and secret tokens remain strictly on the host Mac; the phone interacts solely via account slugs, connection status flags, and user-defined aliases.
- **Stale Store Handling**: Detects unreadable credential stores (`credentialStoreUnreadable`) to distinguish between actual disconnection and transient host-side state lockouts [ios/App/ConnectedAppsView.swift:23-55]().

Sources: `ios/App/SettingsView.swift`, `ios/App/ConnectedAppsView.swift`

---

## Agent Profiles & Model Selection

`AgentProfileView.swift` allows administrators to configure paired bot metadata (such as names, titles, descriptions, and voice assignments) and inspect or modify model selections [ios/App/AgentProfileView.swift:1-141]().

- **Scoped Authority**: Respects administrative boundaries (`session.canAdminister`), restricting configuration changes to authorized sessions [ios/App/AgentProfileView.swift:123-125]().
- **Model Validation**: Dynamically computes available instances (`availableInstances`) and model choices (`selectedModelChoices`) returned by the harness API, validating effort levels against instance capabilities before committing changes [ios/App/AgentProfileView.swift:63-112]().

Sources: `ios/App/AgentProfileView.swift`

---

