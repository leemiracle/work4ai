<!-- source: DeepWiki mcp.deepwiki.com · repo dotabuff/manta · extra page Server-GC Communication · fetched 2026-11-16 -->

# Server-GC Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dota/dota_gcmessages_server.pb.go](dota/dota_gcmessages_server.pb.go)
- [dota/dota_gcmessages_server.proto](dota/dota_gcmessages_server.proto)

</details>



This document covers the protocol buffer message system used for communication from Dota 2 game servers to the Game Coordinator (GC). These messages handle match result reporting, server health monitoring, player status updates, and real-time game state synchronization.

For client-to-GC communication patterns, see [Client-GC Communication](#3.3.2). For shared message structures used across multiple communication channels, see [Common GC Messages](#3.3.1).

## Core Server Information Messages

Game servers register themselves and provide status information to the GC through several key message types. The primary registration message is `CMsgGameServerInfo`, which contains comprehensive server metadata including network configuration, performance metrics, and operational status.

```mermaid
graph TB
    subgraph "Server Registration Flow"
        Server["Game Server"] 
        GC["Game Coordinator"]
        
        Server -->|"CMsgGameServerInfo"| GC
        Server -->|"CMsgConnectedPlayers"| GC
        Server -->|"CMsgServerToGCRealtimeStats"| GC
    end
    
    subgraph "CMsgGameServerInfo Fields"
        ServerInfo["CMsgGameServerInfo"]
        ServerInfo --> ServerType["server_type (GAME|PROXY|DOTA_ONLY)"]
        ServerInfo --> Network["server_public_ip_addr<br/>server_port<br/>server_cluster"]
        ServerInfo --> Performance["server_loadavg<br/>server_game_time"]
        ServerInfo --> Relay["relay_slots_max<br/>relays_connected"]
    end
    
    subgraph "Server Types"
        GAME["GAME: Standard game server"]
        PROXY["PROXY: Relay/proxy server"] 
        DOTA["DOTA_ONLY: Dota-specific server"]
        CUSTOM["CUSTOM_GAME_ONLY: Custom games"]
        EVENT["EVENT_GAME_ONLY: Event games"]
    end
```

**Server Information Message Structure**

| Message Type | Purpose | Key Fields |
|-------------|---------|------------|
| `CMsgGameServerInfo` | Server registration and status | `server_type`, `server_cluster`, `server_loadavg`, `build_version` |
| `CMsgConnectedPlayers` | Active player status | `connected_players`, `game_state`, `send_reason` |
| `CMsgGameserverCrash` | Server crash reporting | `match_id`, `game_state`, `server_steam_id` |

Sources: [dota/dota_gcmessages_server.proto:96-140](), [dota/dota_gcmessages_server.pb.go:739-992]()

## Match Lifecycle Messages

The most critical server-to-GC communication occurs during match completion through the `CMsgGameMatchSignOut` message system. This comprehensive signout process transfers all match data, player statistics, and game metadata to the GC for processing and storage.

```mermaid
sequenceDiagram
    participant GS as "Game Server"
    participant GC as "Game Coordinator"
    
    Note over GS,GC: Match End Sequence
    
    GS->>GC: "CMsgGameMatchSignOutPermissionRequest"
    GC->>GS: "CMsgGameMatchSignOutPermissionResponse"
    
    alt Permission Granted
        GS->>GC: "CMsgGameMatchSignOut"
        Note over GC: Process match data<br/>Update player stats<br/>Calculate rewards
        GC->>GS: "CMsgGameMatchSignoutResponse"
        Note over GS: Receive replay_salt<br/>metadata_private_key<br/>match_details
    else Permission Denied
        Note over GS: Retry after delay or abandon
    end
```

**Match Signout Data Structure**

The `CMsgGameMatchSignOut` message contains extensive match information organized hierarchically:

```mermaid
graph TD
    SignOut["CMsgGameMatchSignOut"] 
    
    SignOut --> MatchMeta["Match Metadata"]
    SignOut --> Teams["teams[]"]
    SignOut --> Stats["Statistics"]
    SignOut --> Events["Events & Tracking"]
    
    MatchMeta --> ID["match_id<br/>duration<br/>date"]
    MatchMeta --> Result["good_guys_win<br/>winning_team"]
    MatchMeta --> Server["cluster<br/>server_version"]
    
    Teams --> Players["CTeam.CPlayer[]"]
    Players --> PlayerCore["steam_id<br/>hero_id<br/>player_slot"]
    Players --> PlayerStats["kills/deaths/assists<br/>gold/xp<br/>items[]<br/>ability_upgrades[]"]
    Players --> PlayerAdvanced["hero_damage_received[]<br/>camps_stacked<br/>wards_placed"]
    
    Stats --> Fantasy["fantasy_stats[]"]
    Stats --> Gameplay["gameplay_stats"]
    Stats --> Performance["ward_placements[]<br/>building_state"]
    
    Events --> Social["social_feed_events[]"]
    Events --> Additional["additional_msgs[]<br/>extra_messages[]"]
```

Sources: [dota/dota_gcmessages_server.proto:193-361](), [dota/dota_gcmessages_server.pb.go:1410-1695]()

## Real-time Game State Updates

Servers continuously update the GC about ongoing match status through several real-time message types. The `CMsgConnectedPlayers` message serves as the primary heartbeat, reporting player connections, game state changes, and significant events.

**Connected Players Send Reasons**

The `CMsgConnectedPlayers.SendReason` enum defines when servers send player updates:

| Send Reason | Trigger Condition |
|------------|-------------------|
| `HEARTBEAT` | Regular status updates |
| `GAME_STATE` | Game state transitions |
| `FIRST_BLOOD` | First blood occurs |
| `PLAYER_CONNECTED` | Player joins |
| `PLAYER_DISCONNECTED_CONSEQUENCES` | Player leaves with penalties |
| `KILLS` | Significant kill events |
| `BUILDING_STATE` | Structure destruction |

```mermaid
graph LR
    subgraph "Real-time Updates"
        ConnectedPlayers["CMsgConnectedPlayers"]
        RealtimeStats["CMsgServerToGCRealtimeStats"] 
        LeaverDetected["CMsgLeaverDetected"]
        LiveScoreboard["CMsgDOTALiveScoreboardUpdate"]
    end
    
    subgraph "Update Triggers"
        Heartbeat["HEARTBEAT<br/>(periodic)"]
        GameEvents["FIRST_BLOOD<br/>KILLS<br/>BUILDING_STATE"]
        PlayerEvents["PLAYER_CONNECTED<br/>PLAYER_DISCONNECTED"]
        StateChange["GAME_STATE<br/>transitions"]
    end
    
    Heartbeat --> ConnectedPlayers
    GameEvents --> ConnectedPlayers
    PlayerEvents --> ConnectedPlayers
    StateChange --> ConnectedPlayers
    
    ConnectedPlayers --> GCProcessing["GC Processing"]
    RealtimeStats --> GCProcessing
    LeaverDetected --> GCProcessing
    LiveScoreboard --> GCProcessing
```

Sources: [dota/dota_gcmessages_server.proto:54-94](), [dota/dota_gcmessages_server.proto:68-81](), [dota/dota_gcmessages_server.pb.go:612-737]()

## Player Status and Leaver Detection

The server monitors player behavior and connection quality, reporting issues to the GC for appropriate action. The leaver detection system tracks disconnections and poor network conditions to distinguish between intentional abandonment and technical difficulties.

**Leaver Detection Flow**

```mermaid
flowchart TD
    PlayerDC["Player Disconnected"]
    
    PlayerDC --> Analyze["Analyze Disconnect"]
    
    Analyze --> CheckNetwork{"Poor Network<br/>Conditions?"}
    Analyze --> CheckReason{"Disconnect<br/>Reason"}
    
    CheckNetwork -->|Yes| PoorNet["CMsgPoorNetworkConditions<br/>detection_type<br/>players[].disconnect_reason"]
    CheckNetwork -->|No| NormalDC["Normal Disconnect"]
    
    CheckReason --> Timeout["NETWORK_DISCONNECT_TIMEOUT"]
    CheckReason --> UserQuit["NETWORK_DISCONNECT_USER_DISCONNECT"]
    CheckReason --> Connection["NETWORK_DISCONNECT_CONNECTION_LOST"]
    
    PoorNet --> LeaverMsg["CMsgLeaverDetected"]
    NormalDC --> LeaverMsg
    Timeout --> LeaverMsg
    UserQuit --> LeaverMsg
    Connection --> LeaverMsg
    
    LeaverMsg --> GCResponse["CMsgLeaverDetectedResponse"]
```

**Poor Network Conditions Types**

The `EPoorNetworkConditionsType` enum categorizes network issues:

- `k_EPoorNetworkConditions_None`: No issues detected
- `k_EPoorNetworkConditions_Unknown`: Unclassified problems  
- `k_EPoorNetworkConditions_MassDisconnect`: Multiple players affected
- `k_EPoorNetworkConditions_ExcessBadQosIntervals`: Quality of service degradation

Sources: [dota/dota_gcmessages_server.proto:142-149](), [dota/dota_gcmessages_server.proto:20-25](), [dota/dota_gcmessages_server.pb.go:994-1079]()

## Performance and Monitoring Messages

Servers report performance metrics and system health to enable the GC to make informed decisions about server allocation and match quality. This includes frame rate data, network statistics, and crash reporting.

**Performance Data Structure**

| Message Type | Performance Metrics | Usage |
|-------------|-------------------|-------|
| `CMsgGameMatchSignOutPerfData` | Frame times, compute times, client performance | Post-match analysis |
| `CMsgServerToGCMatchConnectionStats` | Player ping, packet loss, network quality | Connection monitoring |
| `CMsgGameserverCrash` | Crash context, match state, server details | Failure analysis |

```mermaid
graph TD
    subgraph "Performance Monitoring"
        PerfData["CMsgGameMatchSignOutPerfData"]
        ConnStats["CMsgServerToGCMatchConnectionStats"] 
        CrashReport["CMsgGameserverCrash"]
    end
    
    subgraph "Performance Metrics"
        PerfData --> FrameMetrics["average_frame_time[]<br/>max_frame_time[]<br/>server_average_frame_time"]
        PerfData --> ComputeMetrics["average_compute_time[]<br/>max_compute_time[]"]
        PerfData --> ClientMetrics["average_client_tick_time[]<br/>average_client_simulate_time[]"]
    end
    
    subgraph "Connection Metrics"
        ConnStats --> PlayerConn["Player.account_id<br/>Player.avg_ping_ms<br/>Player.packet_loss"]
        ConnStats --> MatchInfo["match_id<br/>region_id<br/>cluster_id"]
    end
    
    subgraph "Crash Context"
        CrashReport --> CrashMeta["match_id<br/>game_state<br/>server_steam_id"]
        CrashReport --> CrashTech["pid<br/>engine<br/>server_cluster"]
    end
```

Sources: [dota/dota_gcmessages_server.proto:500-523](), [dota/dota_gcmessages_server.proto:707-722](), [dota/dota_gcmessages_server.proto:39-52]()

## Event and Statistics Messages

The server reports various event-specific data and player statistics beyond the core match results. This includes fantasy league statistics, tournament events, community challenges, and special game mode data.

**Event Data Flow**

```mermaid
graph LR
    subgraph "Statistics Collection"
        FantasyStats["CMsgDOTAFantasyFinalPlayerStats<br/>CMsgDOTAFantasyLivePlayerStats"]
        PlayerStats["CMsgSignOutPlayerStats"]
        CommunicationStats["CMsgSignOutCommunicationSummary"]
        MVPStats["CMsgSignOutMVPStats"]
    end
    
    subgraph "Event Systems"
        EventData["CMsgGameMatchSignOutEventGameData"]
        CommunityGoals["CMsgSignOutCommunityGoalProgress"]
        GuildProgress["CMsgSignOutGuildContractProgress<br/>CMsgSignOutGuildChallengeProgress"]
        Challenges["CMsgSignOutUpdatePlayerChallenge"]
    end
    
    subgraph "Special Game Modes"
        Diretide["CMsgMatchDiretideCandy"]
        Overworld["CMsgSignOutOverworld"]
        Craftworks["CMsgSignOutCraftworks"]
        MapStats["CMsgSignOutMapStats"]
    end
    
    FantasyStats --> GCProcessing["GC Event Processing"]
    EventData --> GCProcessing
    Diretide --> GCProcessing
    PlayerStats --> GCProcessing
```

**Communication Summary Tracking**

The `CMsgSignOutCommunicationSummary` provides detailed communication behavior analysis:

- `pings` and `teammate_pings`: Ping usage patterns
- `team_chat_messages` and `all_chat_messages`: Chat activity
- `chat_wheel_messages`: Preset message usage  
- `voice_chat_seconds`: Voice communication duration
- `chat_mutes` and `voice_mutes`: Muting behavior
- `ping_details[]`: Detailed ping type breakdown

Sources: [dota/dota_gcmessages_server.proto:155-161](), [dota/dota_gcmessages_server.proto:419-447](), [dota/dota_gcmessages_server.proto:1151-1190](), [dota/dota_gcmessages_server.proto:1508-1527]()

---

