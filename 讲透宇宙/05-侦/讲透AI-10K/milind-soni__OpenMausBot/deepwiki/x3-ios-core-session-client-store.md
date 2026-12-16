<!-- source: DeepWiki mcp.deepwiki.com · repo milind-soni/OpenMausBot · extra page iOS Core: Session, Client & Store · fetched 2026-11-19 -->

# iOS Core: Session, Client & Store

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
- [server/request-auth.test.ts](server/request-auth.test.ts)
- [server/request-auth.ts](server/request-auth.ts)
- [src/components/PhoneSetupFlow.tsx](src/components/PhoneSetupFlow.tsx)
- [src/components/PhoneSetupSignInRoutes.tsx](src/components/PhoneSetupSignInRoutes.tsx)
- [src/lib/companion-pairing.test.ts](src/lib/companion-pairing.test.ts)
- [src/lib/companion-pairing.ts](src/lib/companion-pairing.ts)
- [src/lib/phone-setup.test.ts](src/lib/phone-setup.test.ts)
- [src/lib/phone-setup.ts](src/lib/phone-setup.ts)

</details>



### Purpose and Scope
This document details the architecture and implementation of the iOS Core layer (`ios/Sources/CompanionCore/` and `ios/App/Session.swift`) within the OpenMausBot codebase. It covers long-lived `Session` lifecycle management, network connection routing and failover (`CandidateRotation`, `CompanionEndpoint`), protocol wire decoding (`Models.swift`), state management, and thread navigation/attention inbox rules.

---

### 1. Session Lifecycle & State Management (`Session.swift`)

The iOS app centers around a single, long-lived `@MainActor` ObservableObject called `Session` [ios/App/Session.swift:42-43](). Because mobile clients endure frequent network interruptions (device locks, backgrounding, Wi-Fi-to-cellular handoffs), `Session` manages connection teardown and recovery explicitly rather than maintaining blind socket subscriptions.

title "Session Lifecycle & Status State Machine"
```mermaid
stateDiagram-v2
    state "unpaired" as unpaired
    state "connecting" as connecting
    state "live" as live
    state "unauthorized" as unauthorized
    state "offline" as offline

    [*] --> unpaired: "InitialLaunch"
    unpaired --> connecting: "PairingCompleteOrStoredToken"
    connecting --> live: "SSEConnected"
    connecting --> offline: "ConnectionFailure"
    live --> offline: "NetworkLostOrBackgrounded"
    live --> unauthorized: "TokenRevokedOr401"
    offline --> connecting: "ReconnectTimerOrNetworkRestored"
    unauthorized --> unpaired: "UserSignOut"
    offline --> unpaired: "UserSignOut"
    live --> unpaired: "UserSignOut"
```
Sources: [ios/App/Session.swift:44-51](), [ios/App/Session.swift:83-104]()

The session state machine tracks connection health via `Session.Status`:
- `.unpaired`: No active connection configuration or token is loaded.
- `.connecting`: Actively attempting TCP/TLS connection or Server-Sent Events (SSE) handshake.
- `.live`: SSE event stream is active and processing `CompanionState` frames.
- `.unauthorized`: The desktop or server revoked the bearer token (HTTP 401/403).
- `.offline(String)`: Network or timeout failure, holding descriptive user advice [ios/App/Session.swift:44-51]().

Sources: [ios/App/Session.swift:42-104]()

---

### 2. Client, Connections & Failover (`Client.swift`, `Failover.swift`, `Endpoint.swift`)

Mobile clients communicate with the harness or companion sidecar via `CompanionClient` [ios/Sources/CompanionCore/Client.swift:1-8()]. The connection target is encapsulated in the `Connection` struct [ios/Sources/CompanionCore/Client.swift:14-105()], which stores cryptographic public keys, discovered host fallback lists, explicit endpoint URLs, and authorization scopes.

title "Failover Route Selection to Code Entity Space"
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Network Address Failure"] --> B["Evaluate Error Code"]
        B --> C["Try Next Stored Route"]
        C --> D["Promote Working Endpoint"]
    end
    subgraph CodeEntitySpace ["Code Entity Space"]
        E["URLError.Code.cannotFindHost"] --> F["ConnectionAdvice.shouldTryAnotherHost"]
        F --> G["CandidateRotation.advanceEndpoint"]
        G --> H["CompanionEndpoint.activeEndpoint"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
Sources: [ios/Sources/CompanionCore/Failover.swift:22-98](), [ios/Sources/CompanionCore/Failover.swift:102-137]()

#### Route Failover and Candidate Rotation
`CandidateRotation` manages endpoint walking when connection attempts fail [ios/Sources/CompanionCore/Failover.swift:22-35()]. 
- Address-shaped failures (DNS resolution errors, timeouts, connection refused) trigger `advanceEndpoint()` [ios/Sources/CompanionCore/Failover.swift:55-75()].
- Application-layer or authorization errors (HTTP 401 Unauthorized, HTTP 400 Bad Request) do *not* rotate endpoints, as swapping hosts will not fix credential or payload errors [ios/Sources/CompanionCore/Failover.swift:102-137()].
- Protected HTTPS routes (such as Cloudflare tunnels) take precedence over cleartext local LAN IP addresses once successfully negotiated, preventing accidental downgrade attacks [ios/Sources/CompanionCore/Failover.swift:65-74()].

Sources: [ios/Sources/CompanionCore/Client.swift:14-105()](), [ios/Sources/CompanionCore/Failover.swift:22-137()]()

---

### 3. Wire Decoding & Companion Models (`Models.swift`)

To maintain sync between the Node.js/TypeScript backend (`server/store.ts`) and Swift, Swift structs in `Models.swift` decode harness JSON payloads [ios/Sources/CompanionCore/Models.swift:1-13()]. Decoding is designed to be lenient: non-essential fields are marked optional so older mobile builds do not crash when encountering newly introduced desktop features.

| Swift Struct | Backend Equivalent | Primary Role |
| :--- | :--- | :--- |
| `OptionCard` | `OptionCard` / Approval payload | Renders permission prompts, question trees, and standing grants (`allowKey`) [ios/Sources/CompanionCore/Models.swift:43-113()] |
| `SkillRequestCardData` | Skill proposal record | Carries cryptographic hashes (`sha256`), preview contents, and security warnings [ios/Sources/CompanionCore/Models.swift:16-41()] |
| `SecretRequestCardData` | Credential prompt record | Manages paused task credential requests secured via HPKE transport [ios/Sources/CompanionCore/Models.swift:137-150()] |
| `ToolActivity` | Tool execution status | Tracks tool execution outcomes, spoken descriptions, and setup steps [ios/Sources/CompanionCore/Models.swift:115-122()] |

Fixture validation tests (`DecodingTests.swift`) read JSON payloads captured from running harness instances to guard against silent API drift [ios/Tests/CompanionCoreTests/DecodingTests.swift:1-13()].

Sources: [ios/Sources/CompanionCore/Models.swift:1-162()](), [ios/Tests/CompanionCoreTests/DecodingTests.swift:1-32()]()

---

### 4. Thread Navigation & Attention Inbox (`ThreadNavigation.swift`, `TaskManagerView.swift`)

Thread management permits users to switch conversations, rename tasks, archive completed runs, or delete dead threads [ios/App/TaskManagerView.swift:4-123()]. 

title "Thread Ordering & Attention Inbox to Code Entity Space"
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Active Task Identification"] --> B["Float Attention Items to Top"]
        B --> C["Separate Open vs Closed vs Archived"]
        C --> D["Task Sheet Roster Presentation"]
    end
    subgraph CodeEntitySpace ["Code Entity Space"]
        E["TaskRules.isCurrent"] --> F["TaskRules.demandsAttention"]
        F --> G["TaskRules.tasks(Bot)"]
        G --> H["TaskManagerView.threadSections"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
Sources: [android/app/src/main/kotlin/com/openmausbot/companion/ui/TaskRules.kt:35-58](), [ios/App/TaskManagerView.swift:32-50]()

#### Attention Rules and Ordering
Threads are sorted and partitioned using deterministic rules shared across mobile runtimes (`TaskRules.kt`, `ThreadNavigation.swift`):
1. **Attention Floating**: Tasks requiring direct user intervention (e.g., waiting on input, active run state, unread messages, or queued sends) float to the top of their respective groups [android/app/src/main/kotlin/com/openmausbot/companion/ui/TaskRules.kt:43-46()].
2. **Partitioning**: Navigable task lists divide active threads from closed helper tasks and archived runs [android/app/src/main/kotlin/com/openmausbot/companion/ui/TaskRules.kt:49-58()].
3. **Guardrails**: A bot cannot delete its final remaining task, ensuring it always has an active communication channel [android/app/src/main/kotlin/com/openmausbot/companion/ui/TaskRules.kt:86-90()].

Sources: [android/app/src/main/kotlin/com/openmausbot/companion/ui/TaskRules.kt:20-119()](), [ios/App/TaskManagerView.swift:4-123()]()

---

