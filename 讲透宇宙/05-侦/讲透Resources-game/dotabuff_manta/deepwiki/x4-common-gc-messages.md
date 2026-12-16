<!-- source: DeepWiki mcp.deepwiki.com · repo dotabuff/manta · extra page Common GC Messages · fetched 2026-11-16 -->

# Common GC Messages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dota/dota_gcmessages_common.pb.go](dota/dota_gcmessages_common.pb.go)
- [dota/dota_gcmessages_common.proto](dota/dota_gcmessages_common.proto)

</details>



This document covers the common Game Coordinator (GC) message types and data structures used throughout the Dota 2 system for player statistics, match data, and general game features. These messages serve as the foundation for communication between various components of the Dota 2 infrastructure.

For client-specific GC communication patterns, see [Client-GC Communication](#3.3.2). For server-specific messaging, see [Server-GC Communication](#3.3.3). Core shared enumerations and fundamental data types are documented in [Core Data Structures](#3.1).

## System Overview

The common GC messages provide standardized data structures for player accounts, match statistics, profile information, and game events that are shared across multiple subsystems in the Dota 2 ecosystem.

```mermaid
graph TB
    subgraph "Common GC Message Categories"
        PlayerData["Player Account Data<br/>CSODOTAGameAccountClient"]
        MatchData["Match Statistics<br/>CMsgDOTAMatch"]
        ProfileData["Profile Cards<br/>CMsgDOTAProfileCard"]
        EventData["Game Events<br/>DOTA_TournamentEvents"]
        PredictionData["Prediction System<br/>CMsgInGamePrediction"]
    end
    
    subgraph "Core Enumerations"
        SessionNeeds["EDOTAGCSessionNeed"]
        PingValues["ESpecialPingValue"]
        TimelineEvents["EBroadcastTimelineEvent"]
    end
    
    subgraph "Consumer Systems"
        ClientUI["Client UI"]
        GameServer["Game Server"]
        WebAPI["Web API"]
        StatsSystem["Statistics System"]
    end
    
    PlayerData --> ClientUI
    PlayerData --> WebAPI
    MatchData --> StatsSystem
    MatchData --> WebAPI
    ProfileData --> ClientUI
    EventData --> StatsSystem
    PredictionData --> ClientUI
    
    SessionNeeds --> PlayerData
    PingValues --> MatchData
    TimelineEvents --> EventData
```

Sources: [dota/dota_gcmessages_common.proto:1-1822]()

## Core Enumerations

### Session Management

The `EDOTAGCSessionNeed` enumeration defines different session requirements for users and game servers within the Dota 2 ecosystem.

| Session Type | Value Range | Purpose |
|--------------|-------------|---------|
| User Sessions | 100-107 | Different UI and game states for players |
| Server Sessions | 200-204 | Game server operational states |

```mermaid
graph LR
    subgraph "User Session States"
        UserNoSession["k_EDOTAGCSessionNeed_UserNoSessionNeeded<br/>100"]
        UserOnlineGame["k_EDOTAGCSessionNeed_UserInOnlineGame<br/>101"]
        UserLocalGame["k_EDOTAGCSessionNeed_UserInLocalGame<br/>102"]
        UserUIConnected["k_EDOTAGCSessionNeed_UserInUIWasConnected<br/>103"]
    end
    
    subgraph "Server Session States"
        ServerOnline["k_EDOTAGCSessionNeed_GameServerOnline<br/>200"]
        ServerLocal["k_EDOTAGCSessionNeed_GameServerLocal<br/>201"]
        ServerIdle["k_EDOTAGCSessionNeed_GameServerIdle<br/>202"]
        ServerRelay["k_EDOTAGCSessionNeed_GameServerRelay<br/>203"]
    end
```

Sources: [dota/dota_gcmessages_common.proto:15-30](), [dota/dota_gcmessages_common.pb.go:79-169]()

### Network Diagnostics

The `ESpecialPingValue` enumeration provides special values for network latency measurements when normal ping data is unavailable.

```mermaid
graph TB
    PingMeasurement["Ping Measurement System"]
    NoData["k_ESpecialPingValue_NoData<br/>16382"]
    Failed["k_ESpecialPingValue_Failed<br/>16383"]
    
    PingMeasurement --> NoData
    PingMeasurement --> Failed
```

Sources: [dota/dota_gcmessages_common.proto:10-13](), [dota/dota_gcmessages_common.pb.go:23-77]()

## Player Account Management

### Game Account Client Data

The `CSODOTAGameAccountClient` message serves as the primary data structure for player account information, containing comprehensive statistics and behavioral data.

```mermaid
graph TB
    subgraph "Player Statistics"
        BasicStats["wins, losses, level<br/>account_id, xp"]
        GameModes["casual_games_played<br/>solo_competitive_games_played<br/>party_competitive_games_played"]
        BehaviorData["player_behavior_score_last_report<br/>leaver_count, leaver_penalty_count"]
    end
    
    subgraph "Account Restrictions"
        ChatRestrictions["prevent_text_chat_until_date<br/>prevent_voice_until_date<br/>prevent_public_text_chat_until_date"]
        GameRestrictions["low_priority_until_date<br/>ranked_matchmaking_ban_until_date<br/>account_disabled_until_date"]
    end
    
    subgraph "Advanced Features"
        Coaching["coach_rating"]
        Roles["role_handicaps"]
        Preferences["favorite_team_packed"]
    end
    
    BasicStats --> CSODOTAGameAccountClient
    GameModes --> CSODOTAGameAccountClient
    BehaviorData --> CSODOTAGameAccountClient
    ChatRestrictions --> CSODOTAGameAccountClient
    GameRestrictions --> CSODOTAGameAccountClient
    Coaching --> CSODOTAGameAccountClient
    Roles --> CSODOTAGameAccountClient
    Preferences --> CSODOTAGameAccountClient
```

| Field Category | Key Fields | Purpose |
|----------------|------------|---------|
| Core Stats | `wins`, `losses`, `level`, `xp` | Basic progression tracking |
| Behavioral | `player_behavior_score_last_report`, `leaver_count` | Conduct monitoring |
| Restrictions | `low_priority_until_date`, `prevent_text_chat_until_date` | Penalty enforcement |
| Game Modes | `solo_competitive_games_played`, `casual_games_played` | Mode-specific statistics |

Sources: [dota/dota_gcmessages_common.proto:135-197](), [dota/dota_gcmessages_common.pb.go:1969-2454]()

### Profile Card System

The `CMsgDOTAProfileCard` message enables players to showcase achievements and statistics through customizable profile displays.

```mermaid
graph TB
    subgraph "Slot Types"
        TrophySlot["Trophy<br/>trophy_id, trophy_score"]
        StatSlot["Stat<br/>wins, commends, games_played"]
        ItemSlot["Item<br/>serialized_item, item_id"]
        HeroSlot["Hero<br/>hero_id, hero_wins, hero_losses"]
        EmoticonSlot["Emoticon<br/>emoticon_id"]
        TeamSlot["Team<br/>team_id"]
    end
    
    ProfileCard["CMsgDOTAProfileCard"]
    
    TrophySlot --> ProfileCard
    StatSlot --> ProfileCard
    ItemSlot --> ProfileCard
    HeroSlot --> ProfileCard
    EmoticonSlot --> ProfileCard
    TeamSlot --> ProfileCard
    
    subgraph "Profile Metadata"
        BadgePoints["badge_points"]
        RankInfo["rank_tier, leaderboard_rank"]
        PlusStatus["is_plus_subscriber"]
    end
    
    BadgePoints --> ProfileCard
    RankInfo --> ProfileCard
    PlusStatus --> ProfileCard
```

Sources: [dota/dota_gcmessages_common.proto:383-447](), [dota/dota_gcmessages_common.pb.go:4970-5827]()

## Match Data Structures

### Core Match Information

The `CMsgDOTAMatch` message provides comprehensive match data including player performance, team information, and game metadata.

```mermaid
graph TB
    subgraph "Match Core Data"
        MatchID["match_id, match_seq_num"]
        Timing["starttime, duration, pre_game_duration"]
        GameMode["game_mode, lobby_type"]
        Outcome["match_outcome, radiant_team_score, dire_team_score"]
    end
    
    subgraph "Team Information"
        TeamData["radiant_team_id, dire_team_id<br/>radiant_team_name, dire_team_name<br/>radiant_team_logo, dire_team_logo"]
        Buildings["tower_status, barracks_status"]
    end
    
    subgraph "Player Performance"
        PlayerStats["kills, deaths, assists<br/>gold, last_hits, denies<br/>hero_damage, tower_damage"]
        Items["item_0 through item_10<br/>ability_upgrades"]
        Advanced["net_worth, support_ability_value<br/>hero_damage_received, hero_damage_dealt"]
    end
    
    subgraph "Broadcast Data"
        Broadcasting["broadcaster_channels"]
        Replay["replay_state, replay_salt"]
    end
    
    MatchID --> CMsgDOTAMatch
    Timing --> CMsgDOTAMatch
    GameMode --> CMsgDOTAMatch
    Outcome --> CMsgDOTAMatch
    TeamData --> CMsgDOTAMatch
    Buildings --> CMsgDOTAMatch
    PlayerStats --> CMsgDOTAMatch
    Items --> CMsgDOTAMatch
    Advanced --> CMsgDOTAMatch
    Broadcasting --> CMsgDOTAMatch
    Replay --> CMsgDOTAMatch
```

Sources: [dota/dota_gcmessages_common.proto:917-1094](), [dota/dota_gcmessages_common.pb.go:10577-16011]()

### Real-time Game Statistics

The `CMsgDOTARealtimeGameStats` message enables live match tracking with detailed player and team information updated during gameplay.

| Component | Key Data | Update Frequency |
|-----------|----------|------------------|
| Player Details | `healthpoints`, `manapoints`, `gold`, `level` | High frequency |
| Team Details | `net_worth`, `score` | Medium frequency |
| Match Details | `game_time`, `game_state` | Constant |
| Graph Data | `graph_gold`, `graph_xp` | Per tick |

Sources: [dota/dota_gcmessages_common.proto:492-673](), [dota/dota_gcmessages_common.pb.go:6018-9728]()

## Event and Tournament Systems

### Tournament Events

The `DOTA_TournamentEvents` enumeration defines significant gameplay moments tracked for tournament broadcasts and statistics.

```mermaid
graph TB
    subgraph "Combat Events"
        FirstBlood["TE_FIRST_BLOOD<br/>0"]
        MultiKill["TE_MULTI_KILL<br/>2"]
        HeroDeny["TE_HERO_DENY<br/>3"]
        Godlike["TE_GODLIKE<br/>6"]
    end
    
    subgraph "Objective Events"
        AegisDeny["TE_AEGIS_DENY<br/>4"]
        AegisStolen["TE_AEGIS_STOLEN<br/>5"]
        EarlyRoshan["TE_EARLY_ROSHAN<br/>10"]
    end
    
    subgraph "Special Events"
        CourierKill["TE_COURIER_KILL<br/>7"]
        Echoslam["TE_ECHOSLAM<br/>8"]
        Rapier["TE_RAPIER<br/>9"]
        BlackHole["TE_BLACK_HOLE<br/>11"]
    end
    
    subgraph "Meta Events"
        GameEnd["TE_GAME_END<br/>1"]
    end
```

Sources: [dota/dota_gcmessages_common.proto:38-51](), [dota/dota_gcmessages_common.pb.go:230-314]()

### Broadcast Timeline Events

The `EBroadcastTimelineEvent` enumeration tracks key moments for broadcast presentation and match analysis.

```mermaid
graph LR
    MatchStart["EBroadcastTimelineEvent_MatchStarted<br/>1"]
    GameStateChange["EBroadcastTimelineEvent_GameStateChanged<br/>2"]
    
    subgraph "Structure Events"
        TowerDeath["EBroadcastTimelineEvent_TowerDeath<br/>3"]
        BarracksDeath["EBroadcastTimelineEvent_BarracksDeath<br/>4"]
        AncientDeath["EBroadcastTimelineEvent_AncientDeath<br/>5"]
    end
    
    subgraph "Combat Events"
        RoshanDeath["EBroadcastTimelineEvent_RoshanDeath<br/>6"]
        HeroDeath["EBroadcastTimelineEvent_HeroDeath<br/>7"]
        TeamFight["EBroadcastTimelineEvent_TeamFight<br/>8"]
        FirstBlood["EBroadcastTimelineEvent_FirstBlood<br/>9"]
    end
    
    MatchStart --> GameStateChange
    GameStateChange --> TowerDeath
    GameStateChange --> HeroDeath
```

Sources: [dota/dota_gcmessages_common.proto:53-63](), [dota/dota_gcmessages_common.pb.go:316-391]()

## Prediction and Fantasy Systems

### In-Game Predictions

The `CMsgInGamePrediction` message supports dynamic prediction systems during live matches, enabling viewer engagement and statistical analysis.

```mermaid
graph TB
    subgraph "Prediction Types"
        Generic["Generic<br/>0"]
        Hero["Hero<br/>1"]
        Team["Team<br/>2"]
        Player["Player<br/>3"]
        YesNo["YesNo<br/>5"]
    end
    
    subgraph "Resolution Logic"
        FirstToPass["FirstToPassQuery<br/>1"]
        LastToPass["LastToPassQuery<br/>2"]
        MaxToPass["MaxToPassQuery<br/>4"]
        MinToPass["MinToPassQuery<br/>5"]
        SumQuery["SumQuery<br/>6"]
    end
    
    subgraph "Game Phases"
        EarlyGame["EarlyGame<br/>0"]
        MidGame["MidGame<br/>1"]
        LateGame["LateGame<br/>2"]
    end
    
    PredictionEngine["CMsgInGamePrediction"]
    
    Generic --> PredictionEngine
    Hero --> PredictionEngine
    Team --> PredictionEngine
    Player --> PredictionEngine
    YesNo --> PredictionEngine
    
    FirstToPass --> PredictionEngine
    LastToPass --> PredictionEngine
    MaxToPass --> PredictionEngine
    MinToPass --> PredictionEngine
    SumQuery --> PredictionEngine
    
    EarlyGame --> PredictionEngine
    MidGame --> PredictionEngine
    LateGame --> PredictionEngine
```

Sources: [dota/dota_gcmessages_common.proto:783-837](), [dota/dota_gcmessages_common.pb.go:10845-14568]()

### Season Predictions

The `CMsgDOTASeasonPredictions` message manages long-term predictions for tournament outcomes and seasonal events.

| Prediction Component | Function | Data Types |
|---------------------|----------|------------|
| `EPredictionType` | Categorizes prediction targets | `Hero`, `Team`, `Player`, `YesNo` |
| `EAnswerType` | Defines response format | `SingleInt`, `MultipleFloat`, `AnswerTeam` |
| Lock Mechanisms | Controls prediction timing | `lock_date`, `lock_on_selection_id` |

Sources: [dota/dota_gcmessages_common.proto:839-892](), [dota/dota_gcmessages_common.pb.go:14583-17263]()

## Data Flow Architecture

### Message Processing Pipeline

```mermaid
graph TB
    subgraph "Data Sources"
        GameServer["Game Server"]
        ClientActions["Client Actions"]
        WebRequests["Web API Requests"]
    end
    
    subgraph "GC Message Router"
        CommonMsgHandler["Common Message Handler"]
        PlayerDataProcessor["Player Data Processor"]
        MatchDataProcessor["Match Data Processor"]
        EventProcessor["Event Processor"]
    end
    
    subgraph "Storage Systems"
        PlayerDB["Player Database<br/>CSODOTAGameAccountClient"]
        MatchDB["Match Database<br/>CMsgDOTAMatch"]
        EventDB["Event Database<br/>Tournament Events"]
        StatisticsDB["Statistics Database<br/>Real-time Stats"]
    end
    
    subgraph "Consumer Services"
        WebAPI["Web API"]
        ClientUI["Client UI"]
        BroadcastSys["Broadcast System"]
        AnalyticsSys["Analytics System"]
    end
    
    GameServer --> CommonMsgHandler
    ClientActions --> CommonMsgHandler
    WebRequests --> CommonMsgHandler
    
    CommonMsgHandler --> PlayerDataProcessor
    CommonMsgHandler --> MatchDataProcessor
    CommonMsgHandler --> EventProcessor
    
    PlayerDataProcessor --> PlayerDB
    MatchDataProcessor --> MatchDB
    EventProcessor --> EventDB
    EventProcessor --> StatisticsDB
    
    PlayerDB --> WebAPI
    MatchDB --> WebAPI
    EventDB --> BroadcastSys
    StatisticsDB --> AnalyticsSys
    
    WebAPI --> ClientUI
    BroadcastSys --> ClientUI
```

Sources: [dota/dota_gcmessages_common.proto:1-1822]()

## Error Handling and Response Codes

### Common Response Patterns

Many GC messages include standardized error handling through result codes and response enumerations:

| Response Type | Example Values | Usage |
|---------------|----------------|-------|
| `EResponse` | `k_eInternalError`, `k_eSuccess`, `k_eTooBusy` | Service availability |
| `ResultCode` | `Success`, `InvalidEvent`, `ServerError` | Action outcomes |
| `EResult` | `eResult_Success`, `eResult_NotFound` | Request processing |

Sources: [dota/dota_gcmessages_common.proto:476-482](), [dota/dota_gcmessages_common.pb.go:958-1021]()

---

