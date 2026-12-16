<!-- source: DeepWiki mcp.deepwiki.com · repo heroiclabs/nakama · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/api-explorer.png
- .github/dashboard.png
- .github/modules.png
- .github/nakama.png
- .github/players.png
- .github/storage.png
- CHANGELOG.md
- README.md
- sample_go_module/README.md
- server/runtime_go_nakama.go
- server/runtime_javascript_nakama.go
- server/runtime_lua_nakama.go

</details>



Nakama is a distributed server for social and realtime games and applications. It provides a comprehensive suite of features for building scalable, social, and interactive gaming experiences. This page introduces the key features and components of Nakama, giving you a high-level understanding of its capabilities and architecture.

For more detailed information on Nakama's architecture, see [Architecture Overview](#1.1). If you're ready to set up your own instance, refer to [Getting Started](#1.2).

## What is Nakama?

Nakama is an open-source, distributed game server designed to provide backend services for games and applications. Written primarily in Go, Nakama is production-ready and supports various game genres and application types by offering robust core features such as user authentication, social interactions, multiplayer systems, storage, leaderboards, and extensibility via custom server logic.

### High-Level System Architecture

```mermaid
graph TB
    subgraph ClientLayer["Client Layer"]
        GameClients["Game Clients<br/>Unity, Mobile, Web, Console"]
    end
    
    subgraph APIGateway["API Gateway Layer"]
        HTTPServer["HTTP/REST Gateway<br/>Port 7350"]
        gRPCServer["gRPC Server<br/>Port 7349"] 
        WSHandler["WebSocket Handler<br/>Real-time /ws"]
        ConsoleUI["Console UI<br/>Port 7351"]
    end
    
    subgraph CoreServer["Core Server Layer"]
        ApiServer["ApiServer<br/>Request Processing"]
        Pipeline["Pipeline<br/>Real-time Message Router"]
        RuntimeManager["Runtime Manager<br/>Multi-Language Support"]
    end
    
    subgraph BusinessLogic["Business Logic Layer"]
        AuthSystem["Authentication<br/>Multiple Providers"]
        SocialGraph["Social Features<br/>Friends/Groups/Parties"]
        StorageEngine["Storage & Accounts<br/>Key-Value + Wallets"]
        MatchSystem["Match System<br/>Authoritative Matches"]
        LeaderboardSystem["Leaderboards<br/>& Tournaments"]
        NotificationSystem["Notifications<br/>& Messaging"]
    end
    
    subgraph Infrastructure["Infrastructure Layer"]
        Database[("PostgreSQL/CockroachDB<br/>Primary Data Store")]
        SessionCache["Session Cache<br/>JWT Tokens & Auth"]
        LeaderboardCache["Leaderboard Cache<br/>Rank Performance"]
        SearchIndex["Search Indices<br/>Bluge/Storage"]
        PrometheusMetrics["Prometheus Metrics<br/>Monitoring"]
    end
    
    GameClients --> HTTPServer
    GameClients --> gRPCServer
    GameClients --> WSHandler
    ConsoleUI --> ApiServer
    
    HTTPServer --> ApiServer
    gRPCServer --> ApiServer
    WSHandler --> Pipeline
    
    ApiServer --> RuntimeManager
    Pipeline --> RuntimeManager
    
    RuntimeManager --> AuthSystem
    RuntimeManager --> SocialGraph
    RuntimeManager --> StorageEngine
    RuntimeManager --> MatchSystem
    RuntimeManager --> LeaderboardSystem
    RuntimeManager --> NotificationSystem
    
    AuthSystem --> Database
    SocialGraph --> Database
    StorageEngine --> Database
    MatchSystem --> SessionCache
    LeaderboardSystem --> LeaderboardCache
    NotificationSystem --> Database
    
    StorageEngine --> SearchIndex
    LeaderboardSystem --> SearchIndex
    
    ApiServer --> PrometheusMetrics
    Pipeline --> PrometheusMetrics
```

Sources: [README.md:8-25](), [README.md:91-95]()

## Core Features

Nakama provides an extensive feature set to build connected games and social applications. These core capabilities include:

| Feature Category       | Capabilities                                                   | Representative Runtime API Functions                                      |
|-----------------------|---------------------------------------------------------------|-------------------------------------------------------------------------|
| Users & Authentication | Register/login via social providers, device ID, email          | `authenticate_apple`, `authenticate_custom`, `authenticate_device`, `authenticate_email`, `authenticate_facebook`, etc. |
| Storage               | Store user records, settings, and custom objects               | `storage_read`, `storage_write`, `storage_delete`, `storage_list`, `storage_index_list` |
| Social                | Friends, blocking, social graph, groups, clans                 | `friends_list`, `friends_add`, `friends_block`, `group_create`, `groups_list` |
| Chat                  | One-on-one, group, and global chat with persistence            | `channel_message_send`, `channel_messages_list`, `channel_id_build`          |
| Multiplayer           | Real-time and turn-based multiplayer with authoritative matches | `match_create`, `match_list`, `match_signal`                                  |
| Leaderboards          | Dynamic leaderboards, rankings, and seasons                    | `leaderboard_create`, `leaderboard_record_write`, `leaderboard_records_list` |
| Tournaments           | Competitive events with scheduling and prizes                  | `tournament_create`, `tournament_join`, `tournament_record_write`           |
| Parties               | Player parties and team communication                           | `party_list` runtime API, real-time party management                        |
| Monetization          | In-app purchase and subscription validation                    | `purchase_validate_apple`, `purchase_validate_google`, `subscription_validate_apple`, etc. |
| Communication         | In-app notifications to client sockets                         | `notification_send`, `notifications_send`, `notifications_list`             |
| Extensibility         | Custom server logic via Lua, JavaScript/TypeScript, or Go      | `register_rpc`, `register_req_before`, `register_rt_after`, etc.            |
| Matchmaking           | Player matching and ticket systems                              | `register_matchmaker_matched`, matchmaker APIs                            |

Recent major features based on changelog include:

- **Fleet Manager API** enabling session-based multiplayer integrations
- **Satori Analytics Client** for live-event messaging and operations
- **Advanced Storage Indexing** with full-text search via Bluge
- **Enhanced Party System** with listing and customizable labels
- **Rebuilt Vue.js Console UI** with Heroic UI library integration

Sources: [README.md:17-28](), [server/runtime_lua_nakama.go:135-325](), [server/runtime_javascript_nakama.go:59-89](), [CHANGELOG.md:8-40]()

## Core System Components

Nakama’s modular architecture cleanly separates concerns and supports scalability and extensibility.

### Code Component Architecture

```mermaid
graph TB
    subgraph ServerCore["Server Core"]
        Config["Config<br/>Configuration Management"]
        Logger["Logger<br/>zap.Logger"]
        Database[("sql.DB<br/>PostgreSQL Connection")]
    end
    
    subgraph CoreRegistries["Core Registries"]
        SessionRegistry["SessionRegistry<br/>Active Sessions"]
        SessionCache["SessionCache<br/>JWT Token Cache"]  
        StatusRegistry["StatusRegistry<br/>User Status"]
        MatchRegistry["MatchRegistry<br/>Active Matches"]
        PartyRegistry["PartyRegistry<br/>Active Parties"]
    end
    
    subgraph BusinessSystems["Business Systems"]
        LeaderboardCache["LeaderboardCache<br/>Rank Performance"]
        LeaderboardRankCache["LeaderboardRankCache<br/>Skiplist Implementation"]
        LeaderboardScheduler["LeaderboardScheduler<br/>Tournament Management"]
        StorageIndex["StorageIndex<br/>Bluge Search Engine"]
        SocialClient["SocialClient<br/>External Auth Providers"]
        Tracker["Tracker<br/>Presence & Location"]
        Metrics["Metrics<br/>Prometheus Integration"]
    end
    
    subgraph RuntimeModules["Runtime Modules"]
        RuntimeLuaNakamaModule["RuntimeLuaNakamaModule"]
        RuntimeJavascriptNakamaModule["RuntimeJavascriptNakamaModule"]  
        RuntimeGoNakamaModule["RuntimeGoNakamaModule"]
    end
    
    subgraph MessageFlow["Message Flow"]
        StreamManager["StreamManager<br/>Real-time Streams"]
        MessageRouter["MessageRouter<br/>Broadcast Engine"]
    end
    
    Config --> Logger
    Config --> Database
    
    SessionRegistry --> SessionCache
    StatusRegistry --> Tracker
    MatchRegistry --> StreamManager
    PartyRegistry --> MessageRouter
    
    LeaderboardCache --> Database
    LeaderboardRankCache --> Database
    StorageIndex --> Database
    
    RuntimeLuaNakamaModule --> Database
    RuntimeLuaNakamaModule --> SessionRegistry
    RuntimeLuaNakamaModule --> StorageIndex
    RuntimeLuaNakamaModule --> SocialClient
    RuntimeLuaNakamaModule --> LeaderboardCache
    RuntimeLuaNakamaModule --> Metrics
    
    RuntimeJavascriptNakamaModule --> Database
    RuntimeJavascriptNakamaModule --> SessionRegistry
    RuntimeJavascriptNakamaModule --> StorageIndex
    
    RuntimeGoNakamaModule --> Database
    RuntimeGoNakamaModule --> SessionRegistry
    RuntimeGoNakamaModule --> StorageIndex
    
    StreamManager --> MessageRouter
    MessageRouter --> Tracker
```

Key architectural layers and responsibilities:

- **Server Core**: Central configuration, logging, and database connectivity.
- **Core Registries**: In-memory state tracking for sessions, matches, user status, and parties.
- **Business Systems**: Feature-specific components like leaderboards, storage indexing, social integrations, presence tracking, and server metrics.
- **Runtime Modules**: Multi-language scripting environments offering unified APIs for custom logic via Lua (`RuntimeLuaNakamaModule`), JavaScript/TypeScript (`RuntimeJavascriptNakamaModule`), and native Go plugins (`RuntimeGoNakamaModule`).
- **Message Flow**: Infrastructure managing real-time data streams and message routing, critical for WebSocket communication and presence.

Each runtime module interacts with core registries and business systems to implement game logic and respond to client requests.

Sources: [server/runtime_lua_nakama.go:62-95](), [server/runtime_javascript_nakama.go:59-89](), [server/runtime_go_nakama.go:43-68](), [sample_go_module/README.md:1-7]()

## Protocols and Communication

Nakama supports multiple client communication protocols effective for a wide range of client platform requirements and latencies:

- **gRPC**: High-performance RPC protocol for structured request/response interactions.
- **HTTP/REST**: Simple and widely compatible API requests.
- **WebSockets**: Bidirectional realtime communication supporting presence, chat, and multiplayer.
- **rUDP**: Optional UDP-based real-time protocol for low-latency game data.

Example: Authenticating a user using the HTTP REST API with device ID:

```bash
curl "127.0.0.1:7350/v2/account/authenticate/device?create=true" \
  --user "defaultkey:" \
  --data '{"id": "someuniqueidentifier"}'
```

Sources: [README.md:72-87]()

## Runtime Environment

Nakama’s extensibility is centered around a multi-language runtime system, allowing custom server logic to be written in:

- **Lua**, interpreted within the GopherLua VM, implemented in `RuntimeLuaNakamaModule`
- **JavaScript/TypeScript**, executed with the Goja VM, implemented in `RuntimeJavascriptNakamaModule`
- **Go**, as compiled plugin modules loaded via standard Go plugin system, implemented in `RuntimeGoNakamaModule`

### Runtime Architecture in Code Terms

```mermaid
graph TB
    subgraph RuntimeEntrypoints["Runtime Entrypoints"]
        RPCFunctions["RPC Functions<br/>Custom Endpoints"]
        BeforeHooks["API Hooks<br/>Before/After Interceptors"]
        MatchHandlers["Match Handlers<br/>Authoritative Logic"]
        EventHandlers["Event Handlers<br/>Tournaments/Leaderboards"]
    end
    
    subgraph RuntimeCores["Runtime Cores"]
        RuntimeLuaNakamaModule["RuntimeLuaNakamaModule<br/>GopherLua VM"]
        RuntimeJavascriptNakamaModule["RuntimeJavascriptNakamaModule<br/>Goja VM"] 
        RuntimeGoNakamaModule["RuntimeGoNakamaModule<br/>Direct Function Calls"]
    end
    
    subgraph UserCode["User Code"]
        LuaScripts["Lua Scripts<br/>.lua files"]
        JSModules["JavaScript/TypeScript<br/>Node.js style modules"]
        GoPlugins["Go Plugins<br/>.so shared objects"]
    end
    
    subgraph NakamaAPI["Nakama Module API"]
        NakamaModuleAPI["Unified API<br/>Database, Storage, Social, etc."]
        RuntimeContext["Runtime Context<br/>User, Session, Environment"]
    end
    
    subgraph CoreServices["Core Services"]
        Database[("Database")]
        SessionRegistry["SessionRegistry"]
        StorageEngine["StorageIndex"]
        SocialClient["SocialClient"]
    end
    
    RPCFunctions --> RuntimeLuaNakamaModule
    RPCFunctions --> RuntimeJavascriptNakamaModule
    RPCFunctions --> RuntimeGoNakamaModule
    
    BeforeHooks --> RuntimeLuaNakamaModule
    BeforeHooks --> RuntimeJavascriptNakamaModule
    BeforeHooks --> RuntimeGoNakamaModule
    
    MatchHandlers --> RuntimeLuaNakamaModule
    MatchHandlers --> RuntimeJavascriptNakamaModule
    MatchHandlers --> RuntimeGoNakamaModule
    
    RuntimeLuaNakamaModule --> LuaScripts
    RuntimeJavascriptNakamaModule --> JSModules
    RuntimeGoNakamaModule --> GoPlugins
    
    RuntimeLuaNakamaModule --> NakamaModuleAPI
    RuntimeJavascriptNakamaModule --> NakamaModuleAPI
    RuntimeGoNakamaModule --> NakamaModuleAPI
    
    NakamaModuleAPI --> Database
    NakamaModuleAPI --> SessionRegistry
    NakamaModuleAPI --> StorageEngine
    NakamaModuleAPI --> SocialClient
```

The runtime environment enables registration of:

| Runtime Capability  | Lua API                         | JavaScript API                     | Go API                         |
|---------------------|--------------------------------|----------------------------------|-------------------------------|
| RPC Registration    | `register_rpc`                  | `initializer.registerRpc`         | `initializer.RegisterRpc`      |
| API Request Hooks   | `register_req_before`, `register_req_after` | `initializer.registerBeforeReq`, `initializer.registerAfterReq` | `initializer.RegisterBeforeReq`, `initializer.RegisterAfterReq` |
| Realtime Hooks       | `register_rt_before`, `register_rt_after` | correspondingly implemented       | correspondingly implemented    |
| Match Handlers      | Custom match functions via `register_matchmaker_matched` and other APIs | Custom match functions            | Custom match functions         |
| Database Access     | Via `sql_query`, `sql_exec`    | Via `nk.sqlQuery`, `nk.sqlExec`  | Via `nk.SqlQuery`, `nk.SqlExec`|

For detailed runtime development see child pages:
- [Lua Runtime](#3.1)
- [JavaScript Runtime](#3.2)
- [Go Runtime](#3.3)
- [Runtime Hooks](#3.4)

Sources: [server/runtime_lua_nakama.go:63-132](), [server/runtime_javascript_nakama.go:60-123](), [server/runtime_go_nakama.go:44-96](), [sample_go_module/README.md:1-27]()

## Administration

Nakama includes a comprehensive web-based administration console accessible by default on port 7351. The console provides capabilities for:

| Feature           | Description                          |
|-------------------|------------------------------------|
| User Management   | View and manage user accounts        |
| Storage Browser   | Inspect and modify storage objects   |
| Leaderboards     | View and manage leaderboard data     |
| Match Monitor     | Observe active matches and sessions  |
| Runtime Modules  | Manage and inspect registered runtime modules |
| Metrics          | View server performance and usage metrics |

The console is embedded tightly into the server binary for convenience and secure access.

Sources: [README.md:91-102]()

## Deployment Options

Nakama can be deployed flexibly to suit various environments:

| Deployment Option       | Description                                        |
|------------------------|--------------------------------------------------|
| Local Development      | Run locally using prebuilt binaries or Docker    |
| Cloud Providers        | Deploy on AWS, Google Cloud, Azure, Digital Ocean|
| Heroic Cloud           | Heroic Labs managed Nakama service                |
| Docker & Docker Compose| Containerized deployment with orchestrated services |

Production deployments typically separate the Nakama server from the database, with recommended CPU, memory, and storage configurations for scaling.

Sources: [README.md:104-114]()

## Getting Started

You can start using Nakama with multiple methods:

1. **Docker Compose** (recommended for fastest local setup)

```bash
docker-compose -f ./docker-compose.yml up
```

2. **Native Binaries**

Run database like CockroachDB, apply migrations, then start Nakama:

```bash
nakama migrate up --database.address "root@127.0.0.1:26257"
nakama --database.address "root@127.0.0.1:26257"
```

3. **Go Plugin Development**

Setup a Go module for custom plugins and build `.so` shared object files loaded at runtime:

```bash
go mod init "plugin_code"
go get -u "github.com/heroiclabs/nakama-common@v1.23.0"
go build -buildmode=plugin -trimpath -o ./plugin_code.so
```

Startup Nakama with `--runtime.path` set to your modules folder.

For detailed setup, see [Getting Started](#1.2).

Sources: [README.md:34-69](), [sample_go_module/README.md:29-72]()

## Client Libraries

Nakama officially supports multiple client libraries to simplify integration:

- .NET (C#)
- Unity Engine
- JavaScript
- Java (Android)
- Unreal Engine
- Godot
- Defold
- Swift (iOS)

These libraries implement Nakama client protocols for streamlined game and app development.

Sources: [README.md:89-90]()

## Next Steps

To deepen your understanding, explore these linked pages:

- [Architecture Overview](#1.1) — Detailed Nakama system architecture
- [Getting Started](#1.2) — Instructions to install and run Nakama locally
- [Server Core](#2) — Server configuration and lifecycle
- [Runtime Environment](#3) — How to extend Nakama with server-side code
- [API and Protocol](#4) — Client-server communication protocols

---

This overview provides the foundational understanding needed before delving into Nakama's more detailed subsystems.

Sources Summary:  
[README.md:8-95](), [server/runtime_lua_nakama.go:62-132](), [server/runtime_javascript_nakama.go:59-123](), [server/runtime_go_nakama.go:43-96](), [sample_go_module/README.md:1-72](), [CHANGELOG.md:8-40]()

---

