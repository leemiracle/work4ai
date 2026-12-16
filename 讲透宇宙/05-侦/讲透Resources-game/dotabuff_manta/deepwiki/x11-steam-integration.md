<!-- source: DeepWiki mcp.deepwiki.com · repo dotabuff/manta · extra page Steam Integration · fetched 2026-11-16 -->

# Steam Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dota/steammessages.pb.go](dota/steammessages.pb.go)
- [dota/steammessages_cloud.steamworkssdk.pb.go](dota/steammessages_cloud.steamworkssdk.pb.go)
- [dota/steammessages_oauth.steamworkssdk.pb.go](dota/steammessages_oauth.steamworkssdk.pb.go)
- [dota/steammessages_publishedfile.steamworkssdk.pb.go](dota/steammessages_publishedfile.steamworkssdk.pb.go)
- [dota/steammessages_unified_base.steamworkssdk.pb.go](dota/steammessages_unified_base.steamworkssdk.pb.go)

</details>



This section documents the Steam platform integration components within the manta Dota 2 replay parser. The Steam Integration provides protocol buffer message definitions and service interfaces for interacting with Steam's backend services, including Cloud storage, OAuth authentication, and Steam Workshop functionality.

For information about Game Coordinator messages specific to Dota 2, see [Game Coordinator Messages](#3.3). For core data structures and enumerations, see [Core Data Structures](#3.1).

## Overview

The Steam Integration system consists of several specialized subsystems that interface with different Steam platform services:

```mermaid
graph TB
    subgraph "Steam Integration Components"
        SteamCore["Steam Core Messages<br/>CMsgProtoBufHeader<br/>CGCSystemMsg_GetAccountDetails"]
        SteamCloud["Steam Cloud Storage<br/>CCloud_* Messages"]
        SteamOAuth["OAuth Authentication<br/>COAuthToken_* Messages"]
        SteamWorkshop["Steam Workshop<br/>CPublishedFile_* Messages"]
        SteamBase["Unified Base Types<br/>EProtoExecutionSite"]
    end
    
    subgraph "Steam Platform Services"
        CloudService["Cloud Storage Service"]
        OAuthService["OAuth Token Service"] 
        WorkshopService["Published File Service"]
        AccountService["Account Details Service"]
    end
    
    SteamCore --> AccountService
    SteamCloud --> CloudService
    SteamOAuth --> OAuthService
    SteamWorkshop --> WorkshopService
    
    SteamBase --> SteamCore
    SteamBase --> SteamCloud
    SteamBase --> SteamOAuth
    SteamBase --> SteamWorkshop
```

**Sources:** [dota/steammessages.pb.go:1-1096](), [dota/steammessages_cloud.steamworkssdk.pb.go:1-820](), [dota/steammessages_oauth.steamworkssdk.pb.go:1-249](), [dota/steammessages_publishedfile.steamworkssdk.pb.go:1-2457](), [dota/steammessages_unified_base.steamworkssdk.pb.go:1-276]()

## Core Steam Message Infrastructure

The foundational Steam messaging system provides platform identification, message routing, and account management capabilities.

### Platform and Message Source Types

The system supports multiple Steam platforms and message sources:

| Platform | Value | Description |
|----------|-------|-------------|
| `k_eGCPlatform_PC` | 1 | Windows PC |
| `k_eGCPlatform_Mac` | 2 | macOS |
| `k_eGCPlatform_Linux` | 3 | Linux |
| `k_eGCPlatform_Android` | 4 | Android |
| `k_eGCPlatform_iOS` | 5 | iOS |

**Sources:** [dota/steammessages.pb.go:24-53]()

### Message Header Structure

All Steam protocol buffer messages use the `CMsgProtoBufHeader` structure for routing and session management:

```mermaid
graph LR
    Header["CMsgProtoBufHeader"] --> ClientInfo["client_steam_id<br/>client_session_id<br/>source_app_id"]
    Header --> JobInfo["job_id_source<br/>job_id_target<br/>target_job_name"]
    Header --> ResultInfo["eresult<br/>error_message"]
    Header --> GCInfo["gc_msg_src<br/>gc_dir_index_source"]
```

**Sources:** [dota/steammessages.pb.go:160-175]()

### Account Details System

The account details system retrieves comprehensive Steam account information through `CGCSystemMsg_GetAccountDetails`:

```mermaid
graph TB
    Request["CGCSystemMsg_GetAccountDetails<br/>steamid: uint64<br/>appid: uint32"] 
    --> Response["CGCSystemMsg_GetAccountDetails_Response"]
    
    Response --> BasicInfo["account_name<br/>persona_name<br/>accountid"]
    Response --> ProfileInfo["is_profile_created<br/>is_profile_public<br/>is_inventory_public"]
    Response --> SecurityInfo["is_vac_banned<br/>is_community_banned<br/>is_trade_banned<br/>is_steamguard_enabled<br/>is_phone_verified<br/>is_two_factor_auth_enabled"]
    Response --> StatsInfo["steam_level<br/>friend_count<br/>account_creation_time"]
```

**Sources:** [dota/steammessages.pb.go:279-376]()

## Steam Cloud Storage

The Steam Cloud storage system provides file management capabilities for user-generated content and game data synchronization.

### Cloud Service Architecture

```mermaid
graph TB
    subgraph "Cloud Service Methods"
        GetUploadInfo["GetUploadServerInfo<br/>CCloud_GetUploadServerInfo_Request<br/>→ server_url"]
        GetFileDetails["GetFileDetails<br/>CCloud_GetFileDetails_Request<br/>→ CCloud_UserFile"]
        EnumerateFiles["EnumerateUserFiles<br/>CCloud_EnumerateUserFiles_Request<br/>→ files[]"]
        DeleteFile["Delete<br/>CCloud_Delete_Request<br/>→ Response"]
    end
    
    subgraph "File Management"
        UserFile["CCloud_UserFile<br/>appid, ugcid, filename<br/>timestamp, file_size<br/>url, steamid_creator"]
    end
    
    GetFileDetails --> UserFile
    EnumerateFiles --> UserFile
```

**Sources:** [dota/steammessages_cloud.steamworkssdk.pb.go:596-635]()

### Cloud File Structure

The `CCloud_UserFile` represents files stored in Steam Cloud:

| Field | Type | Description |
|-------|------|-------------|
| `appid` | uint32 | Application ID |
| `ugcid` | uint64 | User-generated content ID |
| `filename` | string | Original filename |
| `timestamp` | uint64 | Upload timestamp |
| `file_size` | uint32 | File size in bytes |
| `url` | string | Download URL |
| `steamid_creator` | uint64 | Creator's Steam ID |

**Sources:** [dota/steammessages_cloud.steamworkssdk.pb.go:172-184]()

## OAuth Authentication

The OAuth system manages authentication tokens for Steam API access without user prompts.

### OAuth Token Flow

```mermaid
sequenceDiagram
    participant Client
    participant OAuthService["OAuthToken Service"]
    participant SteamAPI["Steam API"]
    
    Client->>OAuthService: "COAuthToken_ImplicitGrantNoPrompt_Request<br/>clientid"
    OAuthService->>SteamAPI: "Validate client credentials"
    SteamAPI-->>OAuthService: "Client validated"
    OAuthService-->>Client: "COAuthToken_ImplicitGrantNoPrompt_Response<br/>access_token, redirect_uri"
```

The `ImplicitGrantNoPrompt` method grants OAuth tokens (grant type 'token') for specified client IDs without user interaction.

**Sources:** [dota/steammessages_oauth.steamworkssdk.pb.go:145-162]()

## Steam Workshop Integration

The Steam Workshop system manages published files, subscriptions, and community content through the `PublishedFile` service.

### Workshop Service Methods

```mermaid
graph TB
    subgraph "Content Management"
        Subscribe["Subscribe<br/>CPublishedFile_Subscribe_Request"]
        Unsubscribe["Unsubscribe<br/>CPublishedFile_Unsubscribe_Request"]
        Publish["Publish<br/>CPublishedFile_Publish_Request<br/>→ publishedfileid"]
        Update["Update<br/>CPublishedFile_Update_Request"]
    end
    
    subgraph "Content Discovery"
        GetDetails["GetDetails<br/>CPublishedFile_GetDetails_Request<br/>→ PublishedFileDetails[]"]
        GetUserFiles["GetUserFiles<br/>CPublishedFile_GetUserFiles_Request<br/>→ user_files[]"]
        RefreshVoting["RefreshVotingQueue<br/>CPublishedFile_RefreshVotingQueue_Request"]
    end
    
    subgraph "File Metadata"
        FileDetails["PublishedFileDetails<br/>title, description, tags<br/>creator, visibility<br/>subscriptions, votes"]
    end
    
    GetDetails --> FileDetails
    GetUserFiles --> FileDetails
```

**Sources:** [dota/steammessages_publishedfile.steamworkssdk.pb.go:2304-2457]()

### Published File Details Structure

The `PublishedFileDetails` contains comprehensive metadata for Workshop content:

```mermaid
graph TB
    subgraph "Core Info"
        Basic["publishedfileid<br/>creator<br/>creator_appid<br/>consumer_appid"]
    end
    
    subgraph "Content"
        Content["title<br/>file_description<br/>filename<br/>file_size<br/>file_url<br/>preview_url"]
    end
    
    subgraph "Community"
        Community["subscriptions<br/>favorited<br/>followers<br/>views<br/>vote_data"]
    end
    
    subgraph "Metadata"
        Meta["tags[]<br/>visibility<br/>time_created<br/>time_updated<br/>workshop_accepted"]
    end
    
    Basic --> Content
    Content --> Community
    Community --> Meta
```

**Sources:** [dota/steammessages_publishedfile.steamworkssdk.pb.go:558-619]()

### Workshop File Publishing

The publishing workflow supports comprehensive content metadata:

| Field | Type | Description |
|-------|------|-------------|
| `cloudfilename` | string | Source file in Steam Cloud |
| `preview_cloudfilename` | string | Preview image file |
| `title` | string | Content title |
| `file_description` | string | Full description |
| `file_type` | uint32 | Workshop file type |
| `visibility` | uint32 | Public/private/friends |
| `tags[]` | string | Content tags |
| `collection_type` | string | Collection classification |

**Sources:** [dota/steammessages_publishedfile.steamworkssdk.pb.go:241-262]()

## Integration with Manta Parser

The Steam Integration components are utilized throughout the manta parser for handling Steam-specific protocol buffer messages encountered in Dota 2 replay files. These messages provide context about user accounts, file references, and Workshop content that may be referenced within game data.

**Sources:** [dota/steammessages.pb.go:1-1096](), [dota/steammessages_cloud.steamworkssdk.pb.go:1-820](), [dota/steammessages_oauth.steamworkssdk.pb.go:1-249](), [dota/steammessages_publishedfile.steamworkssdk.pb.go:1-2457](), [dota/steammessages_unified_base.steamworkssdk.pb.go:1-276]()

---

