<!-- source: DeepWiki mcp.deepwiki.com · repo dotabuff/manta · extra page Client-GC Communication · fetched 2026-11-16 -->

# Client-GC Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dota/dota_gcmessages_client.pb.go](dota/dota_gcmessages_client.pb.go)
- [dota/dota_gcmessages_client.proto](dota/dota_gcmessages_client.proto)

</details>



This document covers the communication protocols between Dota 2 clients and the Game Coordinator (GC) for user-facing features including matchmaking, player reporting, profile management, and social features. For server-to-GC messaging patterns, see [Server-GC Communication](#3.3.3). For general GC message structures and common data types, see [Common GC Messages](#3.3.1).

## Message Categories and Communication Patterns

The client-GC communication system is built around request-response message pairs using Protocol Buffers. Messages are categorized into several functional areas, each serving specific game features and user interactions.

```mermaid
graph TB
    subgraph "Client Application"
        GameClient["Game Client"]
        DotaUI["Dota UI"]
        SteamClient["Steam Client"]
    end
    
    subgraph "Game Coordinator"
        GCCore["GC Core"]
        MatchmakingService["Matchmaking Service"]
        ProfileService["Profile Service"]
        ReportingService["Reporting Service"]
        NotificationService["Notification Service"]
    end
    
    subgraph "Message Categories"
        MatchmakingMsgs["CMsgDOTAMatchmakingStatsRequest<br/>CMsgDOTAMatchmakingStatsResponse"]
        ProfileMsgs["CMsgProfileRequest<br/>CMsgProfileResponse"]
        ReportMsgs["CMsgDOTASubmitPlayerReport<br/>CMsgDOTASubmitPlayerReportResponse"]
        NotificationMsgs["CMsgGCNotificationsRequest<br/>CMsgGCNotificationsUpdate"]
        PopupMsgs["CMsgDOTAPopup"]
    end
    
    GameClient --> MatchmakingMsgs
    DotaUI --> ProfileMsgs
    GameClient --> ReportMsgs
    SteamClient --> NotificationMsgs
    
    MatchmakingMsgs --> MatchmakingService
    ProfileMsgs --> ProfileService
    ReportMsgs --> ReportingService
    NotificationMsgs --> NotificationService
    
    GCCore --> PopupMsgs
```

**Sources:** [dota/dota_gcmessages_client.proto:407-418](), [dota/dota_gcmessages_client.proto:1953-1957](), [dota/dota_gcmessages_client.proto:235-241](), [dota/dota_gcmessages_client.proto:739-741](), [dota/dota_gcmessages_client.proto:145-222]()

## Request-Response Message Pairs

Client-GC communication follows a structured request-response pattern where each client request has a corresponding GC response message type. The system includes comprehensive error handling and result codes.

```mermaid
sequenceDiagram
    participant Client as "Dota Client"
    participant GC as "Game Coordinator"
    
    Client->>GC: "CMsgDOTAMatchmakingStatsRequest"
    GC->>Client: "CMsgDOTAMatchmakingStatsResponse"
    
    Client->>GC: "CMsgDOTASubmitPlayerReport"
    GC->>Client: "CMsgDOTASubmitPlayerReportResponse"
    
    Client->>GC: "CMsgProfileRequest"
    GC->>Client: "CMsgProfileResponse"
    
    Client->>GC: "CMsgGCNotificationsRequest"
    GC->>Client: "CMsgGCNotificationsResponse"
    
    Note over Client,GC: "Asynchronous notifications can be sent at any time"
    
    GC->>Client: "CMsgDOTAPopup"
    GC->>Client: "CMsgGCNotificationsUpdate"
```

**Sources:** [dota/dota_gcmessages_client.proto:407-414](), [dota/dota_gcmessages_client.proto:235-264](), [dota/dota_gcmessages_client.proto:1953-1987](), [dota/dota_gcmessages_client.proto:739-765]()

## Matchmaking and Game Management

The matchmaking system provides clients with real-time statistics about player queues and match group status through dedicated message types.

| Message Type | Direction | Purpose |
|--------------|-----------|---------|
| `CMsgDOTAMatchmakingStatsRequest` | Client → GC | Request current matchmaking statistics |
| `CMsgDOTAMatchmakingStatsResponse` | GC → Client | Provide queue statistics and match group info |
| `CMsgDOTAUpdateMatchmakingStats` | GC → Client | Push updated matchmaking statistics |
| `CMsgDOTAKickedFromMatchmakingQueue` | GC → Client | Notify client of queue removal |

The `CMsgDOTAMatchmakingStatsResponse` contains detailed information about each match group including player counts and server status through the `CMsgMatchmakingMatchGroupInfo` structure.

**Sources:** [dota/dota_gcmessages_client.proto:407-422](), [dota/dota_gcmessages_client.proto:400-405](), [dota/dota_gcmessages_client.proto:326-328]()

## Player Reporting and Conduct System

The reporting system allows players to submit reports for various infractions and receive feedback on previous reports. The system includes both legacy and modern reporting interfaces.

```mermaid
graph LR
    ClientReport["CMsgDOTASubmitPlayerReport"]
    ClientReportV2["CMsgDOTASubmitPlayerReportV2"]
    ReportResponse["CMsgDOTASubmitPlayerReportResponse"]
    ReportResponseV2["CMsgDOTASubmitPlayerReportResponseV2"]
    
    ClientReport --> ReportResponse
    ClientReportV2 --> ReportResponseV2
    
    subgraph "Report Types"
        CommunicationAbuse["Communication Abuse"]
        IntentionalFeeding["Intentional Feeding"]
        Griefing["Griefing"]
        Cheating["Cheating"]
    end
    
    subgraph "Response Codes"
        Success["k_eSuccess"]
        DuplicateReport["k_eDuplicateReport"]
        TooLate["k_eTooLate"]
        NoRemainingReports["k_eNoRemainingReports"]
    end
```

**Sources:** [dota/dota_gcmessages_client.proto:235-310](), [dota/dota_gcmessages_client.proto:1022-1206]()

The `CMsgDOTAReportsRemainingResponse` provides clients with information about available report credits:

- `num_positive_reports_remaining`: Available commendations
- `num_negative_reports_remaining`: Available reports for negative behavior
- `num_comms_reports_remaining`: Available communication reports

**Sources:** [dota/dota_gcmessages_client.proto:226-233]()

## Profile and Hero Management

Profile management encompasses player statistics, hero preferences, and customization features including hero statues and profile cards.

| Message Type | Purpose |
|--------------|---------|
| `CMsgProfileRequest`/`CMsgProfileResponse` | Fetch player profile data including featured heroes and recent matches |
| `CMsgClientToGCSetProfileCardSlots` | Configure profile card display slots |
| `CMsgClientToGCCreateHeroStatue` | Create custom hero statues with specific poses and items |
| `CMsgClientToGCGetAllHeroProgress` | Retrieve All Hero Challenge progress |

The `CMsgProfileResponse` includes comprehensive profile data through nested message types:
- `FeaturedHero`: Hero showcase with equipped items and XP
- `MatchInfo`: Recent match performance data
- `CMsgSuccessfulHero`: Hero-specific achievements

**Sources:** [dota/dota_gcmessages_client.proto:1953-2005](), [dota/dota_gcmessages_client.proto:888-896](), [dota/dota_gcmessages_client.proto:901-911](), [dota/dota_gcmessages_client.proto:813-838]()

## Notification and Popup System

The notification system provides both persistent notifications and immediate popup messages for various game events and system messages.

```mermaid
graph TB
    subgraph "Notification Types"
        PersistentNotifications["CMsgGCNotifications_Notification<br/>- Trophy awards<br/>- Friend activity<br/>- Tournament results"]
        PopupMessages["CMsgDOTAPopup<br/>- Error messages<br/>- System notifications<br/>- Queue status"]
    end
    
    subgraph "Popup Categories"
        LobbyEvents["KICKED_FROM_LOBBY<br/>PARTY_FULL<br/>LOBBY_FULL"]
        MatchmakingEvents["MATCHMAKING_DISABLED<br/>MATCHMAKING_REGION_OFFLINE"]
        SystemEvents["CLIENT_OUT_OF_DATE<br/>VAC_NOT_VERIFIED"]
        GameEvents["TROPHY_AWARDED<br/>RANK_TIER_UPDATED"]
    end
    
    PersistentNotifications --> NotificationService["Notification Service"]
    PopupMessages --> PopupService["Popup Service"]
    
    PopupService --> LobbyEvents
    PopupService --> MatchmakingEvents
    PopupService --> SystemEvents
    PopupService --> GameEvents
```

**Sources:** [dota/dota_gcmessages_client.proto:742-751](), [dota/dota_gcmessages_client.proto:145-222]()

The `CMsgDOTAPopup.PopupID` enum contains over 70 different popup types covering system states, errors, and game events. Notable categories include:
- Lobby management (`KICKED_FROM_LOBBY`, `PARTY_FULL`)
- Matchmaking status (`MATCHMAKING_DISABLED`, `QUEUE_EVENT_STARTING`)
- Achievement notifications (`TROPHY_AWARDED`, `RANK_TIER_UPDATED`)
- Error conditions (`CLIENT_OUT_OF_DATE`, `VAC_NOT_VERIFIED`)

**Sources:** [dota/dota_gcmessages_client.proto:146-210]()

## Social Features and Communication

The social system manages friend interactions, party beacons, and social feeds through dedicated message handlers.

| Feature | Request Message | Response Message |
|---------|----------------|------------------|
| Party Beacons | `CMsgClientToGCUpdatePartyBeacon` | - |
| Beacon Parties | `CMsgClientToGCRequestActiveBeaconParties` | `CMsgGCToClientRequestActiveBeaconPartiesResponse` |
| Social Feed | `CMsgSocialFeedRequest` | `CMsgSocialFeedResponse` |
| Favorite Players | `CMsgClientToGCManageFavorites` | `CMsgGCToClientManageFavoritesResponse` |

The party beacon system allows players to advertise their party availability and discover other parties:

```mermaid
graph LR
    ClientBeacon["CMsgClientToGCUpdatePartyBeacon"]
    BeaconSearch["CMsgClientToGCRequestActiveBeaconParties"]
    JoinRequest["CMsgClientToGCJoinPartyFromBeacon"]
    
    ClientBeacon --> GCBeaconService["GC Beacon Service"]
    BeaconSearch --> GCBeaconService
    JoinRequest --> GCBeaconService
    
    GCBeaconService --> BeaconUpdate["CMsgGCToClientPartyBeaconUpdate"]
    GCBeaconService --> ActiveParties["CMsgGCToClientRequestActiveBeaconPartiesResponse"]
    GCBeaconService --> JoinResponse["CMsgGCToClientJoinPartyFromBeaconResponse"]
```

**Sources:** [dota/dota_gcmessages_client.proto:2508-2546](), [dota/dota_gcmessages_client.proto:2548-2591](), [dota/dota_gcmessages_client.proto:2262-2314]()

## Error Handling and Result Codes

Each message category implements comprehensive error handling through enumerated result codes. Common patterns include:

### Profile Response Codes
```protobuf
enum EResponse {
    k_eInternalError = 0;
    k_eSuccess = 1;
    k_eTooBusy = 2;
    k_eDisabled = 3;
}
```

### Report Response Codes
```protobuf
enum EResult {
    k_eInternalError = 0;
    k_eSuccess = 1;
    k_eDuplicateReport = 2;
    k_eMixedReportFlags = 3;
    k_eTooLate = 4;
    k_eInvalidPregameReport = 5;
    // ... additional error codes
}
```

These standardized error codes allow clients to provide appropriate user feedback and implement retry logic for transient failures.

**Sources:** [dota/dota_gcmessages_client.proto:1974-1979](), [dota/dota_gcmessages_client.proto:243-258](), [dota/dota_gcmessages_client.proto:288-304]()

---

