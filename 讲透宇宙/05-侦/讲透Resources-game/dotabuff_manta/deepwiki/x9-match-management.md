<!-- source: DeepWiki mcp.deepwiki.com · repo dotabuff/manta · extra page Match Management · fetched 2026-11-16 -->

# Match Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dota/dota_gcmessages_common_match_management.pb.go](dota/dota_gcmessages_common_match_management.pb.go)
- [dota/dota_gcmessages_common_match_management.proto](dota/dota_gcmessages_common_match_management.proto)

</details>



This document covers the match management system in the manta parser, which handles party formation, matchmaking coordination, ready checks, and post-match statistics. The system provides protocol buffer message definitions for managing player parties, tracking matchmaking preferences, coordinating ready states, and collecting match performance data.

For information about other game coordinator communication patterns, see [Game Coordinator Messages](#3.3). For details about client-specific messaging, see [Client-GC Communication](#3.3.2).

## Core Data Structures

The match management system is built around several key protocol buffer messages that represent different aspects of the party and matchmaking lifecycle.

### Party and Member Representation

The `CSODOTAParty` message serves as the central data structure for managing player groups, containing member information, matchmaking preferences, and current state. Each party member is represented by `CSODOTAPartyMember` which tracks individual player attributes including coaching status, regional ping data, and lane preferences.

```mermaid
graph TD
    CSODOTAParty["CSODOTAParty"] --> PartyMembers["members: CSODOTAPartyMember[]"]
    CSODOTAParty --> PartyState["state: CSODOTAParty.State"]
    CSODOTAParty --> MatchmakingData["Matchmaking Configuration"]
    
    PartyMembers --> MemberPing["region_ping_codes/times"]
    PartyMembers --> LaneSelection["lane_selection_flags"]
    PartyMembers --> MemberFlags["is_coach, is_plus_subscriber"]
    
    PartyState --> UI["UI (0)"]
    PartyState --> FindingMatch["FINDING_MATCH (1)"]
    PartyState --> InMatch["IN_MATCH (2)"]
    
    MatchmakingData --> GameModes["game_modes"]
    MatchmakingData --> RegionFlags["region_select_flags"]
    MatchmakingData --> MatchType["match_type"]
```

Sources: [dota/dota_gcmessages_common_match_management.proto:86-148]()

### Lane Selection System

The system uses two complementary enumerations for lane selection: `ELaneSelection` for individual lane choices and `ELaneSelectionFlags` for bitfield operations supporting multiple lane preferences.

| Enum Value | Individual Selection | Flag Value | Bitfield Usage |
|------------|---------------------|------------|----------------|
| `k_ELaneSelection_SAFELANE` | 0 | `k_ELaneSelectionFlags_SAFELANE` | 1 |
| `k_ELaneSelection_OFFLANE` | 1 | `k_ELaneSelectionFlags_OFFLANE` | 2 |
| `k_ELaneSelection_MIDLANE` | 2 | `k_ELaneSelectionFlags_MIDLANE` | 4 |
| `k_ELaneSelection_SUPPORT` | 3 | `k_ELaneSelectionFlags_SUPPORT` | 8 |
| `k_ELaneSelection_HARDSUPPORT` | 4 | `k_ELaneSelectionFlags_HARDSUPPORT` | 16 |

The flags system includes predefined groups: `k_ELaneSelectionFlagGroup_CORE` (7) covers carry lanes, `k_ELaneSelectionFlagGroup_SUPPORT` (24) covers support roles, and `k_ELaneSelectionFlagGroup_ALL` (31) represents all positions.

Sources: [dota/dota_gcmessages_common_match_management.proto:10-28]()

## Party Lifecycle Management

### Party State Transitions

Parties progress through defined states managed by the `CSODOTAParty.State` enumeration, coordinating the transition from UI interaction through matchmaking to active gameplay.

```mermaid
stateDiagram-v2
    [*] --> UI
    UI --> FINDING_MATCH: "Start Matchmaking"
    FINDING_MATCH --> IN_MATCH: "Match Found"
    FINDING_MATCH --> UI: "Cancel Search"
    IN_MATCH --> UI: "Match Complete"
    
    note right of UI
        state = 0
        Party formation
        Member management
    end note
    
    note right of FINDING_MATCH
        state = 1
        Matchmaking active
        Ready checks possible
    end note
    
    note right of IN_MATCH
        state = 2
        Game in progress
        Leaver tracking
    end note
```

Sources: [dota/dota_gcmessages_common_match_management.proto:87-91]()

### Invitation System

Party invitations are managed through `CSODOTAPartyInvite` messages containing sender information, target party member details, and invitation metadata. Each party maintains lists of sent and received invitations for coordination.

```mermaid
graph LR
    PartyA["Party A"] --> SendInvite["sent_invites[]"]
    PartyB["Party B"] --> RecvInvite["recv_invites[]"]
    
    SendInvite --> InviteMsg["CSODOTAPartyInvite"]
    RecvInvite --> InviteMsg
    
    InviteMsg --> SenderData["sender_id, sender_name"]
    InviteMsg --> PartyMembers["members: PartyMember[]"]
    InviteMsg --> InviteFlags["as_coach, low_priority_status"]
    
    PartyMembers --> MemberName["name"]
    PartyMembers --> MemberSteamId["steam_id"]
    PartyMembers --> MemberCoach["is_coach"]
```

Sources: [dota/dota_gcmessages_common_match_management.proto:150-165]()

## Matchmaking System

### High Priority Matchmaking

The `EHighPriorityMMState` enumeration controls access to expedited matchmaking based on player behavior and resource availability.

```mermaid
graph TD
    MMCheck{"High Priority Check"} --> Unknown["k_EHighPriorityMM_Unknown (0)"]
    MMCheck --> MissingData["k_EHighPriorityMM_MissingMMData (1)"]
    MMCheck --> ResourceMissing["k_EHighPriorityMM_ResourceMissing (2)"]
    MMCheck --> ManuallyDisabled["k_EHighPriorityMM_ManuallyDisabled (3)"]
    
    MMCheck --> EnabledCheck{"Enabled States (≥64)"}
    EnabledCheck --> AllRoles["k_EHighPriorityMM_AllRolesSelected (65)"]
    EnabledCheck --> UsingResource["k_EHighPriorityMM_UsingResource (66)"]
    EnabledCheck --> FiveStack["k_EHighPriorityMM_FiveStack (67)"]
    EnabledCheck --> HighDemand["k_EHighPriorityMM_HighDemand (68)"]
    
    Unknown --> Disabled["High Priority Disabled"]
    MissingData --> Disabled
    ResourceMissing --> Disabled
    ManuallyDisabled --> Disabled
    
    AllRoles --> Enabled["High Priority Enabled"]
    UsingResource --> Enabled
    FiveStack --> Enabled
    HighDemand --> Enabled
```

Sources: [dota/dota_gcmessages_common_match_management.proto:35-45]()

### Matchmaking Configuration

Party matchmaking behavior is controlled through multiple configuration fields within `CSODOTAParty`, including game mode preferences, regional restrictions, and skill-based matching parameters.

| Field | Purpose | Type |
|-------|---------|------|
| `game_modes` | Bitfield of acceptable game modes | uint32 |
| `matchgroups` | Regional matchmaking groups | uint32 |
| `region_select_flags` | Preferred server regions | uint32 |
| `matchlanguages` | Language preferences | uint32 |
| `matchmaking_flags` | Additional matching criteria | uint32 |
| `solo_queue` | Solo queue restriction | bool |

Sources: [dota/dota_gcmessages_common_match_management.proto:96-147]()

## Ready Check System

### Ready Check Protocol

The ready check system coordinates party member readiness through a request-response-acknowledge pattern using dedicated message types.

```mermaid
sequenceDiagram
    participant Leader as "Party Leader"
    participant Member1 as "Party Member 1"
    participant Member2 as "Party Member 2"
    participant GC as "Game Coordinator"
    
    Leader->>GC: CMsgPartyReadyCheckRequest
    GC->>Leader: CMsgPartyReadyCheckResponse(Success)
    
    GC->>Member1: Ready Check Notification
    GC->>Member2: Ready Check Notification
    
    Member1->>GC: CMsgPartyReadyCheckAcknowledge(Ready)
    Member2->>GC: CMsgPartyReadyCheckAcknowledge(NotReady)
    
    GC->>Leader: CMsgReadyCheckStatus Update
    GC->>Member1: CMsgReadyCheckStatus Update
    GC->>Member2: CMsgReadyCheckStatus Update
```

Sources: [dota/dota_gcmessages_common_match_management.proto:188-197]()

### Ready Check Status Tracking

`CMsgReadyCheckStatus` maintains comprehensive state for active ready checks, including timing information and individual member responses using `EReadyCheckStatus` values.

```mermaid
graph TD
    ReadyCheckStatus["CMsgReadyCheckStatus"] --> Timing["Timing Data"]
    ReadyCheckStatus --> Initiator["initiator_account_id"]
    ReadyCheckStatus --> Members["ready_members[]"]
    
    Timing --> StartTime["start_timestamp"]
    Timing --> FinishTime["finish_timestamp"]
    
    Members --> MemberStatus["ReadyMember"]
    MemberStatus --> AccountId["account_id"]
    MemberStatus --> Status["ready_status"]
    
    Status --> Unknown["k_EReadyCheckStatus_Unknown (0)"]
    Status --> NotReady["k_EReadyCheckStatus_NotReady (1)"]
    Status --> Ready["k_EReadyCheckStatus_Ready (2)"]
```

Sources: [dota/dota_gcmessages_common_match_management.proto:176-186]()

## Post-Match Statistics

### MVP Data System

The `CMvpData` structure captures detailed performance metrics for identifying Most Valuable Players, organizing accolades by player and event type through nested message hierarchies.

```mermaid
graph TD
    CMvpData["CMvpData"] --> StandardMvps["mvps: MvpDatum[]"]
    CMvpData --> EventMvps["event_mvps: MvpDatum[]"]
    
    StandardMvps --> MvpDatum["MvpDatum"]
    EventMvps --> MvpDatum
    
    MvpDatum --> PlayerSlot["player_slot"]
    MvpDatum --> Accolades["accolades: MvpAccolade[]"]
    
    Accolades --> AccoladeType["type: MvpAccoladeType"]
    Accolades --> AccoladeValue["detail_value"]
    
    AccoladeType --> BasicStats["kills, deaths, assists"]
    AccoladeType --> EconomicStats["net_worth, item_value, support_gold_spent"]
    AccoladeType --> GameplayStats["wards_placed, dewards, camps_stacked"]
    AccoladeType --> HeroSpecific["Hero-specific achievements"]
```

Sources: [dota/dota_gcmessages_common_match_management.proto:209-506]()

### Accolade Types

The `MvpAccoladeType` enumeration defines hundreds of specific achievement categories, ranging from basic gameplay statistics to hero-specific performance metrics.

| Category | Examples | Value Range |
|----------|----------|-------------|
| Basic Stats | `kills`, `deaths`, `assists` | 1-3 |
| Economic | `net_worth`, `item_value`, `support_gold_spent` | 5-7 |
| Map Control | `wards_placed`, `dewards`, `camps_stacked` | 8-10 |
| General Events | `kKillEaterEvent_Killing_Sprees`, `kKillEaterEvent_Towers_Destroyed` | 13-15 |
| Hero-Specific | `kKillEaterEventType_Invoker_SunstrikeKills` | 16+ |
| Custom | `Custom_KillStreak` | 274 |

Sources: [dota/dota_gcmessages_common_match_management.proto:212-494]()

### Matchmaking Statistics

`CMsgMatchMatchmakingStats` provides post-match analysis of the matchmaking process, including queue time metrics and behavior score variance assessment using `EMatchBehaviorScoreVariance`.

```mermaid
graph LR
    MatchStats["CMsgMatchMatchmakingStats"] --> QueueMetrics["Queue Time Analysis"]
    MatchStats --> BehaviorAnalysis["Behavior Score Analysis"]
    
    QueueMetrics --> AvgTime["average_queue_time"]
    QueueMetrics --> MaxTime["maximum_queue_time"]
    
    BehaviorAnalysis --> Variance["behavior_score_variance"]
    
    Variance --> Invalid["k_EMatchBehaviorScoreVariance_Invalid (0)"]
    Variance --> Low["k_EMatchBehaviorScoreVariance_Low (1)"]
    Variance --> Medium["k_EMatchBehaviorScoreVariance_Medium (2)"]
    Variance --> High["k_EMatchBehaviorScoreVariance_High (3)"]
```

Sources: [dota/dota_gcmessages_common_match_management.proto:203-207](), [dota/dota_gcmessages_common_match_management.proto:61-66]()

## Leaver Detection and Game State

The `CMsgLeaverState` message tracks disconnection events and their impact on match validity, providing essential data for determining whether match results should be recorded or discarded.

```mermaid
graph TD
    LeaverState["CMsgLeaverState"] --> GameContext["Game Context"]
    LeaverState --> LeaverStatus["Leaver Analysis"]
    LeaverState --> MatchValidity["Match Validity"]
    
    GameContext --> LobbyState["lobby_state"]
    GameContext --> GameState["game_state: DOTA_GameState"]
    
    LeaverStatus --> LeaverDetected["leaver_detected"]
    LeaverStatus --> FirstBlood["first_blood_happened"]
    LeaverStatus --> MassDisconnect["mass_disconnect"]
    
    MatchValidity --> DiscardResults["discard_match_results"]
```

Sources: [dota/dota_gcmessages_common_match_management.proto:167-174]()

---

