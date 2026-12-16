<!-- source: DeepWiki mcp.deepwiki.com · repo heroiclabs/nakama · page 12 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- go.mod
- go.sum
- internal/satori/satori.go
- internal/satori/satori_test.go
- main.go
- server/api.go
- server/api_group.go
- server/config.go
- server/console.go
- server/console_group.go
- server/core_authenticate.go
- server/core_friend.go
- server/core_group.go
- server/core_leaderboard.go
- server/core_link.go
- server/core_multi.go
- server/core_notification.go
- server/core_storage.go
- server/core_storage_test.go
- server/core_tournament.go
- server/core_wallet.go
- server/core_wallet_test.go
- server/leaderboard_cache.go
- server/leaderboard_rank_cache_test.go
- server/match_handler.go
- server/match_registry.go
- server/pipeline_match.go
- server/runtime.go
- server/runtime_go.go
- server/runtime_go_match_core.go
- server/runtime_go_nakama.go
- server/runtime_javascript.go
- server/runtime_javascript_init.go
- server/runtime_javascript_match_core.go
- server/runtime_javascript_nakama.go
- server/runtime_lua.go
- server/runtime_lua_match_core.go
- server/runtime_lua_nakama.go
- social/social.go
- vendor/github.com/heroiclabs/nakama-common/runtime/runtime.go
- vendor/modules.txt

</details>



This glossary defines technical terms, domain concepts, and jargon specific to the Nakama codebase. It serves as a reference for onboarding engineers to understand how high-level game backend concepts map to specific Go types and internal systems.

## Core System Terms

### Session
A session represents a connected client. It is identified by a unique `session_id` and contains authentication context such as `user_id`, `username`, and custom `vars` [vendor/github.com/heroiclabs/nakama-common/runtime/runtime.go:125-138](). 
*   **Code Entity:** `Session` interface and `sessionRegistry` which manages active connections [server/api.go:85-89]().
*   **Lifecycle:** Sessions are cached in the `SessionCache` and validated via a JWT token [server/api.go:84-85]().

### Runtime
The logic layer that allows developers to write custom server-side code in **Lua**, **JavaScript/TypeScript**, or **Go**. 
*   **Code Entity:** `Runtime` struct in [server/api.go:94]().
*   **Modules:** Language-specific modules like `RuntimeLuaNakamaModule` [server/runtime_lua_nakama.go:63-96]() and `RuntimeJavascriptNakamaModule` [server/runtime_javascript_nakama.go:60-90]() expose the Nakama API to the guest scripts.

### Hook
A mechanism to intercept and modify the behavior of Nakama's internal APIs. 
*   **Before Hooks:** Executed before an API request is processed [server/runtime_lua_nakama.go:138]().
*   **After Hooks:** Executed after an API request is processed [server/runtime_lua_nakama.go:139]().

## Multiplayer and Realtime

### Match
A single instance of a multiplayer game. Matches can be **Relayed** (client-to-client via server) or **Authoritative** (logic runs on the server).
*   **Match Handler:** For authoritative matches, this is the set of functions (`match_init`, `match_loop`, etc.) that govern the game state [server/match_handler.go:1-20]().
*   **Match Registry:** The central system that manages match lifecycles across the cluster [server/match_registry.go:1-30]().

### Presence
A record of a user being "present" on a specific stream (like a match, chat room, or notification feed).
*   **Tracker:** The system responsible for tracking presences and notifying other users of joins/leaves [server/api.go:89]().
*   **Stream:** A unique identifier for a communication channel [server/api.go:91]().

## Data and Economy

### Storage Object
A JSON document stored in the database, owned by a user or the system.
*   **Permissions:** Controlled via `read` and `write` flags (0 = no access, 1 = owner read/write, 2 = public read) [server/core_storage.go:1-50]().
*   **Storage Index:** A specialized system for indexing and searching storage objects [server/api.go:81]().

### Leaderboard / Tournament
Systems for tracking scores and rankings.
*   **Leaderboard Cache:** An in-memory cache of leaderboard metadata to avoid frequent DB lookups [server/leaderboard_cache.go:1-20]().
*   **Rank Cache:** A specialized cache for calculating user ranks in real-time [server/api.go:83]().
*   **Tournament:** A leaderboard with a duration, reset schedule, and optional join requirements [server/core_tournament.go:46-60]().

## Code Entity Mapping

The following diagram bridges natural language concepts to the specific Go types and files used in the Nakama core.

### System Entry Points
"This diagram shows how a request flows from the network into the core Go entities."

```mermaid
graph TD
    subgraph "Network Space"
        A["Client Request"]
    end

    subgraph "Code Entity Space"
        B["ApiServer"]
        C["grpcServer"]
        D["grpcGatewayServer"]
        E["SessionRegistry"]
        F["Pipeline"]
    end

    A -->|"gRPC/REST"| B
    B -->|"Registers"| C
    B -->|"Registers"| D
    B -->|"Validates"| E
    B -->|"Processes RT"| F
```
Sources: [server/api.go:74-97](), [server/api.go:158-180]()

### Runtime Integration
"This diagram associates the abstract 'Runtime' concept with the multi-language implementation files."

```mermaid
graph LR
    subgraph "Natural Language"
        R["Runtime Engine"]
        H["Hooks & RPCs"]
    end

    subgraph "Code Entity Space"
        R -->|"Implementation"| L["RuntimeLuaNakamaModule"]
        R -->|"Implementation"| J["RuntimeJavascriptNakamaModule"]
        R -->|"Implementation"| G["RuntimeGoNakamaModule"]
        
        L --- L_File["server/runtime_lua_nakama.go"]
        J --- J_File["server/runtime_javascript_nakama.go"]
        G --- G_File["server/runtime_go_nakama.go"]
        
        H -->|"Registry"| Init["Initializer"]
    end
```
Sources: [server/runtime_lua_nakama.go:63](), [server/runtime_javascript_nakama.go:60](), [server/runtime_go_nakama.go:44](), [vendor/github.com/heroiclabs/nakama-common/runtime/runtime.go:37]()

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **DSN** | Database Source Name. The connection string used to connect to Postgres/CockroachDB. | [main.go:157-158]() |
| **IAP** | In-App Purchase. Systems for validating receipts from Apple, Google, etc. | [server/config.go:52]() |
| **MFA** | Multi-Factor Authentication. | [server/config.go:56]() |
| **Satori** | Heroic Labs' Live-ops platform integrated into Nakama. | [internal/satori/satori.go:1-20]() |
| **Protobuf** | Protocol Buffers. The serialization format used for gRPC and internal state. | [server/api.go:54]() |
| **JSONPB** | The Nakama-specific marshaler for converting Protobuf messages to/from JSON. | [main.go:57-65]() |
| **Cron** | A standard format for scheduling tournament resets or leaderboard rotations. | [server/core_tournament.go:30]() |

## Domain Logic Constants

*   **Execution Modes:** The context in which runtime code is running. Common modes include `rpc`, `before`, `after`, `match`, and `matchmaker` [vendor/github.com/heroiclabs/nakama-common/runtime/runtime.go:109-111]().
*   **Context Keys:** Standard keys used to extract metadata from the Go `context.Context` object, such as `user_id`, `username`, and `vars` [server/api.go:63-71]().

Sources: [server/api.go:1-100](), [main.go:1-100](), [server/runtime_lua_nakama.go:1-150](), [vendor/github.com/heroiclabs/nakama-common/runtime/runtime.go:100-163]()