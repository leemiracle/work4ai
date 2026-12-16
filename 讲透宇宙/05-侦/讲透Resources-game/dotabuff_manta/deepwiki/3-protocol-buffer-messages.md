<!-- source: DeepWiki mcp.deepwiki.com · repo dotabuff/manta · page 3 Protocol Buffer Messages · fetched 2026-11-16 -->

# Protocol Buffer Messages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dota/base_gcmessages.pb.go](dota/base_gcmessages.pb.go)
- [dota/dota_gcmessages_msgid.pb.go](dota/dota_gcmessages_msgid.pb.go)
- [dota/dota_gcmessages_msgid.proto](dota/dota_gcmessages_msgid.proto)
- [dota/dota_match_metadata.pb.go](dota/dota_match_metadata.pb.go)
- [dota/dota_match_metadata.proto](dota/dota_match_metadata.proto)
- [dota/dota_shared_enums.pb.go](dota/dota_shared_enums.pb.go)
- [dota/dota_shared_enums.proto](dota/dota_shared_enums.proto)

</details>



This document covers the comprehensive Protocol Buffer message system that serves as the primary communication layer for Dota 2 replay parsing and Game Coordinator interactions. The protobuf messages define the structured data formats used throughout the manta parser for processing game events, player statistics, match metadata, and client-server communications.

For information about how these messages are processed by the parser engine, see [Parser Engine](#2.1). For details on callback registration and event handling, see [Callbacks and Events](#2.3).

## Message System Architecture

The Protocol Buffer message system in manta is organized into several interconnected categories that handle different aspects of Dota 2 data communication:

```mermaid
graph TB
    subgraph "Core Message Categories"
        BaseGC["Base GC Messages<br/>EGCBaseMsg<br/>Party & Lobby Management"]
        SharedEnums["Shared Enumerations<br/>DOTA_GameMode<br/>DOTA_GameState<br/>DOTA_GC_TEAM"]
        MessageIDs["Message ID Registry<br/>EDOTAGCMsg<br/>7000+ Message Types"]
        MatchData["Match Metadata<br/>CDOTAMatchMetadata<br/>Player & Team Stats"]
    end
    
    subgraph "Specialized Categories"
        UserClient["User & Client Messages<br/>Reports, Profiles<br/>Economy Integration"]
        GCCommon["GC Common Messages<br/>Player Stats<br/>Match Management"]
        ServerGC["Server-GC Messages<br/>Match Sign-out<br/>Health Monitoring"]
        Fantasy["Fantasy League Messages<br/>Player Cards<br/>DPC Features"]
    end
    
    SharedEnums --> BaseGC
    SharedEnums --> MatchData
    MessageIDs --> BaseGC
    MessageIDs --> UserClient
    MessageIDs --> GCCommon
    MessageIDs --> ServerGC
    
    BaseGC --> UserClient
    BaseGC --> GCCommon
    MatchData --> GCCommon
    GCCommon --> Fantasy
```

**Message Type Hierarchy**
```mermaid
graph TD
    Proto["Protocol Buffer Messages"]
    
    Proto --> Core["Core Data Structures"]
    Proto --> User["User & Client Messages"]
    Proto --> GC["Game Coordinator Messages"]
    Proto --> Special["Specialized Types"]
    
    Core --> Enums["Shared Enumerations<br/>DOTA_GameMode, DOTA_GameState"]
    Core --> IDs["Message IDs<br/>EDOTAGCMsg"]
    Core --> Meta["Match Metadata<br/>CDOTAMatchMetadata"]
    
    User --> Reports["Player Reports<br/>CMsgSubmitPlayerReport"]
    User --> Economy["Economy Messages<br/>CMsgGCStorePurchaseInit"]
    User --> Social["Social Features<br/>CMsgInviteToParty"]
    
    GC --> Common["Common GC<br/>Stats & Events"]
    GC --> Client["Client-GC<br/>Matchmaking & Reports"]
    GC --> Server["Server-GC<br/>Match Results"]
    
    Special --> Fantasy["Fantasy Leagues<br/>Player Cards"]
    Special --> Match["Match Management<br/>Lobbies & Teams"]
    Special --> Steam["Steam Integration<br/>OAuth & Cloud"]
```

Sources: [dota/base_gcmessages.pb.go:1-50](), [dota/dota_shared_enums.pb.go:1-50](), [dota/dota_gcmessages_msgid.pb.go:1-50](), [dota/dota_match_metadata.pb.go:1-50]()

## Core Message Flow

The message processing pipeline demonstrates how different protobuf message types interact within the manta parser:

```mermaid
sequenceDiagram
    participant Parser as "Parser Engine"
    participant Demo as "Demo Packet Processor"
    participant Proto as "Protobuf Decoder"
    participant Dispatch as "Message Dispatcher"
    participant Callbacks as "User Callbacks"
    
    Parser->>Demo: "Process binary replay data"
    Demo->>Proto: "Extract protobuf messages"
    
    alt "Base GC Message"
        Proto->>Proto: "Decode EGCBaseMsg"
        Proto->>Dispatch: "CMsgInviteToParty"
    else "Match Metadata"
        Proto->>Proto: "Decode CDOTAMatchMetadata"
        Proto->>Dispatch: "Player stats & team data"
    else "Game Events"
        Proto->>Proto: "Decode EDOTAGCMsg"
        Proto->>Dispatch: "Game state changes"
    end
    
    Dispatch->>Callbacks: "Invoke registered handlers"
    Callbacks->>Parser: "Process structured data"
```

Sources: [dota/base_gcmessages.pb.go:783-860](), [dota/dota_match_metadata.pb.go:94-259](), [dota/dota_gcmessages_msgid.pb.go:23-50]()

## Message ID Organization

The `EDOTAGCMsg` enumeration provides a comprehensive registry of over 1000 message types organized by functional ranges:

| Range | Purpose | Example Messages |
|-------|---------|------------------|
| 7000-7099 | Core functionality | `k_EMsgGCGameMatchSignOut`, `k_EMsgGCPracticeLobbyCreate` |
| 7100-7199 | Team management | `k_EMsgGCCreateTeam`, `k_EMsgGCTeamInvite_InviterToGC` |
| 7200-7299 | Matchmaking | `k_EMsgGCMatchmakingStatsRequest`, `k_EMsgGCBotGameCreate` |
| 7300-7399 | Events & tournaments | `k_EMsgGCFantasyLivePlayerStats`, `k_EMsgGC_TournamentItemEvent` |
| 7400-7499 | Compendium & events | `k_EMsgGCCompendiumSetSelection`, `k_EMsgDOTAGetPlayerMatchHistory` |
| 8000+ | Extended features | `k_EMsgClientToGCPlayerStatsRequest`, `k_EMsgGCLobbyList` |

**Message Range Distribution**
```mermaid
graph LR
    Range7000["7000-7099<br/>Core Functions<br/>Match Sign-out<br/>Practice Lobbies"]
    Range7100["7100-7199<br/>Team Management<br/>Team Creation<br/>Member Invites"]
    Range7200["7200-7299<br/>Matchmaking<br/>Bot Games<br/>Statistics"]
    Range7300["7300-7399<br/>Events<br/>Fantasy Stats<br/>Tournaments"]
    Range7400["7400-7499<br/>Compendium<br/>Player History<br/>Event Points"]
    Range8000["8000+<br/>Extended Features<br/>Player Stats<br/>Social Feed"]
    
    Range7000 --> Range7100
    Range7100 --> Range7200
    Range7200 --> Range7300
    Range7300 --> Range7400
    Range7400 --> Range8000
```

Sources: [dota/dota_gcmessages_msgid.pb.go:25-266](), [dota/dota_gcmessages_msgid.proto:6-285]()

## Shared Enumeration System

The shared enumeration system provides consistent data type definitions across all message categories:

**Game State Enumerations**
```mermaid
graph TB
    GameMode["DOTA_GameMode<br/>AP, CM, RD, SD<br/>TURBO, MUTATION"]
    GameState["DOTA_GameState<br/>INIT, HERO_SELECTION<br/>GAME_IN_PROGRESS"]
    Teams["DOTA_GC_TEAM<br/>GOOD_GUYS, BAD_GUYS<br/>BROADCASTER, SPECTATOR"]
    
    GameMode --> Matches["Match Configuration"]
    GameState --> Matches
    Teams --> Matches
    
    Events["EEvent<br/>INTERNATIONAL_2024<br/>FROSTIVUS_2024"]
    Ranks["ERankType<br/>Casual, Ranked<br/>BehaviorPrivate"]
    Connection["DOTAConnectionStateT<br/>CONNECTED<br/>DISCONNECTED"]
    
    Events --> PlayerData["Player Statistics"]
    Ranks --> PlayerData
    Connection --> PlayerData
```

**Combat and Fantasy Systems**
```mermaid
graph LR
    Combat["DOTA_COMBATLOG_TYPES<br/>DAMAGE, HEAL<br/>MODIFIER_ADD<br/>DEATH, ABILITY"]
    Fantasy["Fantasy_Roles<br/>CORE, SUPPORT<br/>OFFLANE, MID"]
    Scoring["Fantasy_Scoring<br/>KILLS, DEATHS<br/>GPM, TOWER_KILLS"]
    
    Combat --> GameEvents["Game Event Processing"]
    Fantasy --> FantasyLeagues["Fantasy League System"]
    Scoring --> FantasyLeagues
```

Sources: [dota/dota_shared_enums.pb.go:23-149](), [dota/dota_shared_enums.proto:6-33](), [dota/dota_shared_enums.pb.go:616-663]()

## Match Metadata Structure

The match metadata system provides comprehensive post-game data through nested protobuf structures:

**Core Metadata Hierarchy**
```mermaid
graph TB
    MetaFile["CDOTAMatchMetadataFile<br/>version, match_id<br/>metadata, private_metadata"]
    
    MetaFile --> Metadata["CDOTAMatchMetadata"]
    MetaFile --> Private["CDOTAMatchPrivateMetadata"]
    
    Metadata --> Teams["Team[]<br/>dota_team, players<br/>graph_experience"]
    Metadata --> Lobby["lobby_id<br/>report_until_time"]
    Metadata --> Events["event_game_custom_table<br/>primary_event_id"]
    
    Teams --> Players["Player[]<br/>ability_upgrades<br/>player_slot, kills"]
    Players --> Stats["avg_kills_x16<br/>fight_score<br/>farm_score"]
    Players --> Items["ItemPurchase[]<br/>InventorySnapshot[]<br/>EconItem[]"]
    
    Private --> CombatData["Combat Segments<br/>Damage by Ability<br/>Healing by Ability"]
    Private --> GraphData["Win Probability<br/>Position Streams<br/>String Names"]
```

**Player Data Structure**
```mermaid
graph TD
    Player["CDOTAMatchMetadata_Team_Player"]
    
    Player --> Core["Core Stats<br/>player_slot, team_number<br/>avg_kills_x16, best_gpm_x16"]
    Player --> Combat["Combat Data<br/>kills[], items[]<br/>fight_score, support_score"]
    Player --> Events["Event Data<br/>event_points, wager_winnings<br/>cavern_challenge_active"]
    Player --> Items["Item Systems<br/>equipped_econ_items[]<br/>inventory_snapshot[]"]
    Player --> Progress["Progress Tracking<br/>strange_gem_progress[]<br/>contract_progress[]"]
    
    Events --> Challenges["Challenge Results<br/>CavernChallengeResult[]<br/>SubChallenge[]"]
    Events --> Rewards["Reward Grants<br/>ActionGrant[]<br/>CandyGrant[]"]
```

Sources: [dota/dota_match_metadata.pb.go:23-92](), [dota/dota_match_metadata.proto:15-259](), [dota/dota_match_metadata.pb.go:141-212]()

## Base Game Coordinator Messages

The base GC message system handles fundamental client-server communication:

**Party and Lobby Management**
```mermaid
graph LR
    Invite["CMsgInviteToParty<br/>steam_id, client_version<br/>team_id, as_coach"]
    Response["CMsgPartyInviteResponse<br/>party_id, accept<br/>client_version"]
    Created["CMsgInvitationCreated<br/>group_id, steam_id<br/>user_offline"]
    
    Invite --> Response
    Response --> Created
    
    LobbyInvite["CMsgInviteToLobby<br/>steam_id<br/>client_version"]
    LobbyResponse["CMsgLobbyInviteResponse<br/>lobby_id, accept<br/>custom_game_crc"]
    
    LobbyInvite --> LobbyResponse
```

**Store and Economy Integration**
```mermaid
graph TB
    Purchase["CMsgGCStorePurchaseInit<br/>country, language<br/>currency"]
    LineItems["CGCStorePurchaseInit_LineItem[]<br/>item_def_id, quantity<br/>cost_in_local_currency"]
    Response["CMsgGCStorePurchaseInitResponse<br/>result, txn_id"]
    
    Purchase --> LineItems
    LineItems --> Response
    
    PingData["CMsgClientPingData<br/>relay_codes[], relay_pings[]<br/>region_codes[], region_pings[]"]
    Purchase --> PingData
```

Sources: [dota/base_gcmessages.pb.go:783-915](), [dota/base_gcmessages.pb.go:578-647](), [dota/base_gcmessages.pb.go:704-781]()

---

