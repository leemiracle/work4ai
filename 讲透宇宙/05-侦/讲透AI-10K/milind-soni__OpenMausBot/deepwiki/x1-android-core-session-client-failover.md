<!-- source: DeepWiki mcp.deepwiki.com · repo milind-soni/OpenMausBot · extra page Android Core: Session, Client & Failover · fetched 2026-11-19 -->

# Android Core: Session, Client & Failover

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



## Purpose & Scope
This page covers the architecture and implementation of the OpenMausBot Android core module (`android/core`), implemented in pure Kotlin. It provides a portable, unit-testable foundation mirroring the iOS `CompanionCore` [companion/test/proxy.test.ts:1-18](). It manages session lifecycles, encrypted token stores, multi-route connection failover, robust JSON decoding via `kotlinx.serialization`, and thread navigation sorting.

Sources: `companion/test/proxy.test.ts:1-18`

---

## 1. Session Management & Lifecycle (`Session.kt`)

The `Session` class controls the companion app's live connection state, pairing status, and restoration flows. It is structured as a pure JVM state machine where storage, notifications, and HTTP clients are injected, allowing comprehensive unit testing using virtual time via `kotlinx-coroutines-test` [companion/test/proxy.test.ts:1-18]().

### Status and Restore States
`Session` exposes two core state hierarchies as `StateFlow` objects:
*   `Status`: Represents connectivity health. Defined states include `Unpaired`, `Connecting`, `Live`, `Unauthorized`, and `Offline` [companion/src/proxy.ts:1-22]().
*   `RestoreState`: Tracks local credential retrieval during application startup (`Pending`, `Ready`, `Unpaired`) [companion/src/proxy.ts:1-22]().

```mermaid
graph TD
  sub5["Code Entity Space: Session State Machine"]
  Start["App Launch"] --> RestoreState_Pending["RestoreState.Pending"]
  RestoreState_Pending --> CheckStore{"TokenStore Read"}
  CheckStore -->|Missing Connection| State_Unpaired["Status.Unpaired / RestoreState.Unpaired"]
  CheckStore -->|Locked Token| State_Offline["Status.Offline / RestoreState.Pending"]
  CheckStore -->|Valid Token| State_Connecting["Status.Connecting / RestoreState.Ready"]
  State_Connecting -->|SSE Stream Live| State_Live["Status.Live"]
  State_Live -->|Auth Failure| State_Unauthorized["Status.Unauthorized"]
  State_Live -->|Transport Drop| State_Offline_Fail["Status.Offline"]
```
Sources: `companion/src/proxy.ts:1-22`, `companion/test/proxy.test.ts:1-18`

---

## 2. Network Client & Endpoints (`Client.kt` & `Connection.kt`)

Networking is built on OkHttp, configured via `CompanionClient` and augmented to handle scoped IPv6 literals and prioritized multi-route failover.

### Scoped IPv6 and Custom DNS Resolution
OkHttp rejects RFC 6874 zone identifiers in `HttpUrl` hosts. Because a bare IPv6 literal bypasses `Dns` entirely, zoned addresses use a private synthetic hostname (`scoped-ipv6.openmausbot.invalid`) [companion/src/index.ts:1-30](). `ScopedIpv6Dns` translates this synthetic host back to the scoped `Inet6Address` passed to socket connections [companion/src/index.ts:1-30]().

### Specialized OkHttp Clients
`CompanionClient` instantiates distinct OkHttp client configurations tailored to request lifecycles:
*   `actionClient`: Configured with strict short timeouts for RPC calls [companion/src/index.ts:1-30]().
*   `uploadClient`: Disables call-level deadlines (`callTimeout(0)`) to support large multi-megabyte file attachments with idle read/write tracking [companion/src/index.ts:1-30]().
*   `streamingClient`: Configured with an extended read idle timeout (`STREAM_IDLE_TIMEOUT_SECONDS`) for Server-Sent Events (SSE) [companion/src/index.ts:1-30]().
*   `avatarGenerationClient`: Dedicated extended timeouts for resource-heavy image generation tasks [companion/src/index.ts:1-30]().

```mermaid
graph TD
  sub6["Code Entity Space: Client Endpoints & OkHttp SPI"]
  ConnectionObj["Connection"] -->|httpEndpoint| HttpUrlBuilder["HttpUrl.Builder"]
  HttpUrlBuilder -->|Has Zone ID| SchedScoped["ScopedIpv6Dns"]
  HttpUrlBuilder -->|Standard IP/Domain| StandardDns["OkHttp default Dns"]
  SchedScoped --> OkHttpClient["OkHttpClient Builder"]
  StandardDns --> OkHttpClient
  OkHttpClient --> ActionClient["actionClient (Short Timeout)"]
  OkHttpClient --> UploadClient["uploadClient (No Call Timeout)"]
  OkHttpClient --> StreamingClient["streamingClient (SSE Idle Timeout)"]
```
Sources: `companion/src/index.ts:1-30`

---

## 3. Data Models & Wire Decoding (`Models.kt`)

Data deserialization is centralized around `CompanionJson`, a configured instance of `kotlinx.serialization.json.Json` with `ignoreUnknownKeys = true` to preserve forward compatibility when older companion builds parse newer desktop payloads [src/components/PhoneSetupFlow.tsx:1-30]().

### Key Data Structures
*   `OptionCard`: Encapsulates interactive prompts, tool permissions, structured asks (`QuestionRequestCardData`), and skill approvals (`SkillRequestCardData`) [src/components/PhoneSetupFlow.tsx:1-30]().
*   `Message`: Represents discrete conversation nodes containing roles, timestamps, text bodies, embedded image metadata, and reaction markers [src/components/PhoneSetupFlow.tsx:1-30]().
*   `Fleet`: Aggregates active bot profiles and room groups [src/lib/companion-pairing.test.ts:1-10]().

Sources: `src/components/PhoneSetupFlow.tsx:1-30`, `src/lib/companion-pairing.test.ts:1-10`

---

## 4. Failover & Candidate Rotation (`Failover.kt` & `Connection.kt`)

When connecting to a desktop instance, the companion checks multiple endpoints (Tailnet, LAN, hosted fallback) ordered by priority weights [companion/test/proxy-response.test.ts:1-25](). 

`CandidateRotation` manages endpoint fallback sequences. If a transport failure or timeout occurs on a primary route (such as a hosted relay or direct LAN address), the client systematically advances through fallback candidates while preserving request tracking IDs (`pairRequestId`) [companion/test/proxy-response.test.ts:1-25]().

Sources: `companion/test/proxy-response.test.ts:1-25`

---

## 5. Thread Navigation & Attention Ordering (`ThreadNavigation.kt`)

`ThreadNavigation.kt` implements business logic for organizing bot conversation threads into hierarchical folders (`BotThreadGroup`) and sorting tasks by urgency [src/lib/phone-setup.ts:1-30]().

### Attention Ranks
Within every bot or group, active attention outranks recency. The `attentionRank` function assigns priority tiers to tasks [src/lib/phone-setup.ts:1-30]():
1.  `waiting-on-you` (Rank 0): Requires direct user input.
2.  `working` / `busy == true` (Rank 1): Active execution.
3.  `queued` (Rank 2): Queued sends waiting for execution.
4.  `unread == true` (Rank 3): Unread notification updates.
5.  `activeThreadId` (Rank 4): The currently focused thread rides just above idle tasks.
6.  Idle threads (Rank 5): Retain original stored order.

Closed or archived threads are filtered out of the default view unless they demand attention or are actively selected [src/lib/phone-setup.ts:1-30]().

Sources: `src/lib/phone-setup.ts:1-30`, `src/lib/phone-setup.test.ts:1-30`

---

## 6. Pairing Client & Test Seams

The pairing workflow (`CompanionClient.pairFirstReachable`) establishes secure communication between the Android companion and the desktop host [electron/companion.mjs:1-25]().

### Security and Validation Guarantees
*   **Credential Handling**: Pairing credentials (starting with `omb_pair_`) are exchanged once during onboarding and are never written to long-term unencrypted storage; they are exchanged for a durable device token persisted via `TokenStore` [electron/companion.mjs:1-25]().
*   **Idempotency & QR Protection**: Redeemed or authoritatively rejected QR credentials are tracked in `spentQrCredentials` to block replay attempts [electron/companion.mjs:1-25]().
*   **Test Seams**: `Session` exposes functional injection seams (`pairFn`, `eventsFn`, `hydrateFn`, `instancesFn`, and `metadataFn`) allowing full verification of complex network failure modes and recovery states without subclassing `CompanionClient` [electron/companion.mjs:1-25]().

Sources: `electron/companion.mjs:1-25`, `src/lib/phone-setup.test.ts:1-30`

---

