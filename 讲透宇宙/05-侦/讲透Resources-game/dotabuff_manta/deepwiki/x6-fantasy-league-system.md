<!-- source: DeepWiki mcp.deepwiki.com · repo dotabuff/manta · extra page Fantasy League System · fetched 2026-11-16 -->

# Fantasy League System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dota/dota_gcmessages_client_fantasy.pb.go](dota/dota_gcmessages_client_fantasy.pb.go)
- [dota/dota_gcmessages_client_fantasy.proto](dota/dota_gcmessages_client_fantasy.proto)

</details>



## Purpose and Scope

The Fantasy League System handles Dota 2's fantasy sports functionality, including player card management, fantasy crafting mechanics, and DPC (Dota Pro Circuit) integration. This system enables users to create fantasy rosters using player cards, craft fantasy items through tablet mechanics, and participate in tournament predictions.

For general Game Coordinator message patterns, see [Game Coordinator Messages](#3.3). For Steam integration aspects, see [Steam Integration](#3.4.3).

## System Architecture

The Fantasy League System is built around several interconnected components that handle different aspects of fantasy gameplay:

```mermaid
graph TB
    subgraph "Fantasy League Core"
        PlayerCards["Player Card System<br/>CMsgClientToGCGetPlayerCardRoster*"]
        FantasyCrafting["Fantasy Crafting System<br/>CMsgClientToGCFantasyCrafting*"]
        DPCIntegration["DPC Integration<br/>CMsgDOTAFantasyDPCLeagueStatus"]
    end
    
    subgraph "Data Models"
        PlayerInfo["Player Information<br/>CMsgDOTAPlayerInfo"]
        TeamRoster["Team Rosters<br/>CMsgDOTATeamRoster"]
        TabletData["Tablet Data<br/>CMsgDotaFantasyCraftingTabletData"]
        UserData["User Data<br/>CMsgDotaFantasyCraftingUserData"]
    end
    
    subgraph "Legacy Systems"
        PassportSystem["Passport System<br/>CMsgDOTAPassportVote"]
        Leaderboards["Leaderboards<br/>CMsgDOTALeaderboards"]
    end
    
    PlayerCards --> PlayerInfo
    PlayerCards --> TeamRoster
    FantasyCrafting --> TabletData
    FantasyCrafting --> UserData
    DPCIntegration --> PlayerInfo
    DPCIntegration --> TeamRoster
    PassportSystem --> PlayerInfo
```

Sources: [dota/dota_gcmessages_client_fantasy.proto:1-570]()

## Player Card System

The Player Card System manages fantasy rosters where users can assign player cards to roster slots for specific leagues and time periods.

### Core Operations

| Operation | Request Message | Response Message | Purpose |
|-----------|----------------|------------------|---------|
| Get Roster | `CMsgClientToGCGetPlayerCardRosterRequest` | `CMsgClientToGCGetPlayerCardRosterResponse` | Retrieve current roster configuration |
| Set Roster | `CMsgClientToGCSetPlayerCardRosterRequest` | `CMsgClientToGCSetPlayerCardRosterResponse` | Update roster slot assignments |
| Batch Get | `CMsgClientToGCBatchGetPlayerCardRosterRequest` | `CMsgClientToGCBatchGetPlayerCardRosterResponse` | Retrieve multiple rosters |

### Player Card Roster Flow

```mermaid
sequenceDiagram
    participant Client
    participant GC as "Game Coordinator"
    participant DB as "Fantasy Database"
    
    Client->>GC: "CMsgClientToGCGetPlayerCardRosterRequest"
    Note over Client,GC: "league_id, fantasy_period"
    
    GC->>DB: "Query roster for league/period"
    DB->>GC: "Roster data"
    
    GC->>Client: "CMsgClientToGCGetPlayerCardRosterResponse"
    Note over GC,Client: "player_card_item_id[], score, percentile"
    
    Client->>GC: "CMsgClientToGCSetPlayerCardRosterRequest"
    Note over Client,GC: "slot, player_card_item_id"
    
    GC->>DB: "Validate & update roster"
    DB->>GC: "Update result"
    
    GC->>Client: "CMsgClientToGCSetPlayerCardRosterResponse"
    Note over GC,Client: "Result enum"
```

Sources: [dota/dota_gcmessages_client_fantasy.proto:207-283]()

### Roster Management

The `CMsgClientToGCSetPlayerCardRosterRequest` supports several validation scenarios through its result enumeration:

```mermaid
graph TD
    SetRequest["CMsgClientToGCSetPlayerCardRosterRequest"]
    
    SetRequest --> ValidateLeague["Validate league_id"]
    SetRequest --> ValidateSlot["Validate slot number"]
    SetRequest --> ValidateOwnership["Validate card ownership"]
    SetRequest --> ValidateTimestamp["Check lock timestamp"]
    
    ValidateLeague --> ErrorInvalidLeague["ERROR_INVALID_LEAGUE_ID"]
    ValidateSlot --> ErrorInvalidSlot["ERROR_INVALID_SLOT"]
    ValidateOwnership --> ErrorNotOwned["ERROR_PLAYER_CARD_NOT_OWNED"]
    ValidateTimestamp --> ErrorLocked["ERROR_LOCKED_TIMESTAMP"]
    
    ValidateLeague --> Success["SUCCESS"]
    ValidateSlot --> Success
    ValidateOwnership --> Success
    ValidateTimestamp --> Success
```

Sources: [dota/dota_gcmessages_client_fantasy.proto:267-283]()

## Fantasy Crafting System

The Fantasy Crafting System implements a complex crafting mechanic using tablets, gems, and various operations for enhancing fantasy performance.

### Crafting Data Structure

```mermaid
graph TB
    subgraph "User Data"
        UserData["CMsgDotaFantasyCraftingUserData"]
        AvailableRolls["available_rolls[]"]
        PeriodTokens["period_roll_tokens<br/>Map<period, tokens>"]
        PeriodScores["period_scores<br/>Map<period, PeriodScore>"]
    end
    
    subgraph "Tablet Data"
        TabletData["CMsgDotaFantasyCraftingTabletData"]
        TabletPeriodData["tablet_period_data<br/>Map<period, PeriodData>"]
        Tablets["tablets[]"]
        Gems["gems[]"]
    end
    
    UserData --> AvailableRolls
    UserData --> PeriodTokens
    UserData --> PeriodScores
    TabletData --> TabletPeriodData
    TabletPeriodData --> Tablets
    Tablets --> Gems
```

Sources: [dota/dota_gcmessages_client_fantasy.proto:344-407]()

### Crafting Operations

The crafting system supports multiple operation types through `CMsgClientToGCFantasyCraftingPerformOperation`:

| Operation | Purpose | Response Data |
|-----------|---------|---------------|
| Generate Tablets | Create new tablets for selected players | `player_choices[]` |
| Reroll Options | Refresh available choices | Updated `user_data` |
| Upgrade Tablets | Enhance existing tablets | Updated `tablet_data` |
| Select Player | Choose player for tablet creation | Updated `tablet_data` |

### Crafting Response Flow

```mermaid
sequenceDiagram
    participant Client
    participant GC as "Game Coordinator"
    participant CraftingEngine as "Crafting Engine"
    
    Client->>GC: "CMsgClientToGCFantasyCraftingPerformOperation"
    Note over Client,GC: "operation_id, tablet_id, extra_data"
    
    GC->>CraftingEngine: "Execute operation"
    
    alt Generate Tablets
        CraftingEngine->>CraftingEngine: "Create tablets for players"
        CraftingEngine->>GC: "player_choices[]"
    else Reroll Options  
        CraftingEngine->>CraftingEngine: "Consume tokens, refresh"
        CraftingEngine->>GC: "Updated user_data"
    else Upgrade Tablets
        CraftingEngine->>CraftingEngine: "Enhance tablet properties"
        CraftingEngine->>GC: "Updated tablet_data"
    end
    
    GC->>Client: "CMsgClientToGCFantasyCraftingPerformOperationResponse"
    Note over GC,Client: "EResponse, updated data"
```

Sources: [dota/dota_gcmessages_client_fantasy.proto:429-462]()

## DPC Integration

The DPC (Dota Pro Circuit) Integration connects fantasy functionality with professional tournament data.

### League Status Management

```mermaid
graph TB
    subgraph "League Status"
        LeagueStatus["CMsgDOTAFantasyDPCLeagueStatus"]
        LeagueInfos["league_infos[]"]
    end
    
    subgraph "League Info Details"
        LeagueInfo["LeagueInfo"]
        LeagueId["league_id"]
        LeagueName["league_name"]  
        Timestamps["start_timestamp<br/>end_timestamp<br/>day_timestamps[]"]
        RosterStatus["ERosterStatus<br/>(UNSET|PARTIAL|FULL|CONCLUDED)"]
    end
    
    LeagueStatus --> LeagueInfos
    LeagueInfos --> LeagueInfo
    LeagueInfo --> LeagueId
    LeagueInfo --> LeagueName
    LeagueInfo --> Timestamps
    LeagueInfo --> RosterStatus
```

Sources: [dota/dota_gcmessages_client_fantasy.proto:285-303]()

### DPC Search System

The DPC search functionality enables finding players, teams, and leagues:

```mermaid
graph LR
    subgraph "Search Input"
        SearchFlags["ESearchResultsDesired<br/>Players|Teams|Leagues|All"]
    end
    
    subgraph "Search Results"
        SearchResults["CMsgDOTADPCSearchResults"]
        Players["players[]<br/>id, name, real_name"]
        Teams["teams[]<br/>id, name, url"]
        Leagues["leagues[]<br/>id, name"]
    end
    
    SearchFlags --> SearchResults
    SearchResults --> Players
    SearchResults --> Teams  
    SearchResults --> Leagues
```

Sources: [dota/dota_gcmessages_client_fantasy.proto:305-333]()

## Legacy Passport System

The Passport System represents legacy fantasy functionality from earlier Dota 2 tournaments, particularly The International 2013.

### Passport Selection Types

The `DOTA_2013PassportSelectionIndices` enum defines various selection categories:

| Category | Range | Purpose |
|----------|-------|---------|
| All-Star Players | 0-9 | Player selections for all-star matches |
| West Qualifiers | 10-24 | Western qualifier predictions |
| East Qualifiers | 25-39 | Eastern qualifier predictions |
| Team Cup | 40-43 | Team and player selections with locks |
| Event Predictions | 44-87 | Various tournament predictions |
| Solo Predictions | 88-95 | Individual player predictions |

### Passport Vote Structure

```mermaid
graph TB
    subgraph "Passport Vote"
        PassportVote["CMsgDOTAPassportVote"]
        TeamVotes["team_votes[]"]
        GenericSelections["generic_selections[]"]
        StampedPlayers["stamped_players[]"]
        CardChallenges["player_card_challenges[]"]
    end
    
    subgraph "Vote Components"
        TeamGuess["CMsgDOTAPassportVoteTeamGuess<br/>winner_id, runnerup_id"]
        GenericSelection["CMsgDOTAPassportVoteGenericSelection<br/>selection_index, selection"]
        StampedPlayer["CMsgDOTAPassportStampedPlayer<br/>steam_id, stamp_level"]
        CardChallenge["CMsgDOTAPassportPlayerCardChallenge<br/>challenge_id"]
    end
    
    PassportVote --> TeamVotes
    PassportVote --> GenericSelections
    PassportVote --> StampedPlayers
    PassportVote --> CardChallenges
    
    TeamVotes --> TeamGuess
    GenericSelections --> GenericSelection
    StampedPlayers --> StampedPlayer
    CardChallenges --> CardChallenge
```

Sources: [dota/dota_gcmessages_client_fantasy.proto:8-205]()

## Player Information Model

The `CMsgDOTAPlayerInfo` message serves as the core data structure for player information across fantasy systems:

### Player Data Schema

```mermaid
erDiagram
    CMsgDOTAPlayerInfo {
        uint32 account_id
        string name
        string country_code
        Fantasy_Roles fantasy_role
        uint32 team_id
        string team_name
        string team_tag
        string sponsor
        bool is_locked
        bool is_pro
        string real_name
        uint32 total_earnings
        string team_url_logo
        string team_abbreviation
    }
    
    Results {
        uint32 league_id
        uint32 placement
        uint32 earnings
    }
    
    AuditEntry {
        uint32 start_timestamp
        uint32 end_timestamp
        uint32 team_id
        string team_name
        string team_tag
        string team_url_logo
    }
    
    CMsgDOTAPlayerInfo ||--o{ Results : "has results"
    CMsgDOTAPlayerInfo ||--o{ AuditEntry : "has audit_entries"
```

Sources: [dota/dota_gcmessages_client_fantasy.proto:107-139]()

The Fantasy League System provides comprehensive fantasy sports functionality through these interconnected components, supporting both modern crafting mechanics and legacy tournament prediction systems within the broader Dota 2 ecosystem.

---

