<!-- source: DeepWiki mcp.deepwiki.com · repo 4sval/FModel · page 9 External Integration · fetched 2026-11-16 -->

# External Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/Creator/Bases/FN/BaseAssembledMesh.cs](FModel/Creator/Bases/FN/BaseAssembledMesh.cs)
- [FModel/Framework/FRestRequest.cs](FModel/Framework/FRestRequest.cs)
- [FModel/Services/DiscordService.cs](FModel/Services/DiscordService.cs)
- [FModel/ViewModels/ApiEndpointViewModel.cs](FModel/ViewModels/ApiEndpointViewModel.cs)
- [FModel/ViewModels/ApiEndpoints/DillyApiEndpoints.cs](FModel/ViewModels/ApiEndpoints/DillyApiEndpoints.cs)
- [FModel/ViewModels/ApiEndpoints/FModelApiEndpoint.cs](FModel/ViewModels/ApiEndpoints/FModelApiEndpoint.cs)
- [FModel/ViewModels/BackupManagerViewModel.cs](FModel/ViewModels/BackupManagerViewModel.cs)
- [FModel/ViewModels/UpdateViewModel.cs](FModel/ViewModels/UpdateViewModel.cs)
- [FModel/Views/BackupManager.xaml.cs](FModel/Views/BackupManager.xaml.cs)

</details>



## Purpose and Scope

This document describes how FModel integrates with external services, APIs, and native libraries to extend its functionality. FModel relies on external systems for dynamic configuration (AES keys, mappings, news), native compression/decompression (Oodle, Zlib, Detex), audio processing (VgmStream), and user presence features (Discord Rich Presence).

For information about the CUE4Parse library integration (the core parsing engine), see [CUE4Parse Integration](#3.1). For information about file provider architecture that consumes manifests, see [File Provider Architecture](#3.2).

---

## Integration Architecture

The following diagram shows the major external integration points in FModel, bridging high-level services to their corresponding code entities:

```mermaid
graph TB
    subgraph "FModel Application Space"
        ApplicationVM["ApplicationViewModel"]
        ApiEndpointVM["ApiEndpointViewModel"]
        DiscordHandler["DiscordHandler"]
        BackupManagerVM["BackupManagerViewModel"]
        UpdateVM["UpdateViewModel"]
    end
    
    subgraph "External API Providers"
        FModelApi["FModelApiEndpoint"]
        GitHubApi["GitHubApiEndpoint"]
        DillyApi["DillyApiEndpoint"]
        EpicApi["EpicApiEndpoint"]
        DynamicApi["DynamicApiEndpoint"]
    end
    
    subgraph "External Libraries & SDKs"
        Oodle["Oodle DLL"]
        Detex["Detex DLL"]
        VgmStream["VgmStream CLI"]
        DiscordSDK["DiscordRPC SDK"]
    end
    
    ApiEndpointVM -->|"manages"| FModelApi
    ApiEndpointVM -->|"manages"| GitHubApi
    ApiEndpointVM -->|"manages"| DillyApi
    
    BackupManagerVM -->|"uses"| DillyApi
    UpdateVM -->|"uses"| GitHubApi
    UpdateVM -->|"uses"| FModelApi
    
    ApplicationVM -->|"InitOodle()"| Oodle
    ApplicationVM -->|"InitDetex()"| Detex
    ApplicationVM -->|"InitVgmStream()"| VgmStream
    
    DiscordHandler -->|"wraps"| DiscordSDK
```

**Sources:** [FModel/ViewModels/ApiEndpointViewModel.cs:18-35](), [FModel/ViewModels/ApplicationViewModel.cs:196-276](), [FModel/Services/DiscordService.cs:15-47](), [FModel/ViewModels/BackupManagerViewModel.cs:21-30]()

---

## API Communication

For detailed documentation on endpoints and models, see [API Communication](#9.1).

### API Endpoint System
FModel uses a centralized `ApiEndpointViewModel` to manage all external API communications via `RestSharp`. It instantiates specialized providers for different services [FModel/ViewModels/ApiEndpointViewModel.cs:10-35]().

*   **FModelApiEndpoint**: Handles news, donators, game-specific designs, and application updates [FModel/ViewModels/ApiEndpoints/FModelApiEndpoint.cs:24-91]().
*   **DillyApiEndpoint**: Manages game backups and Fortnite-specific manifests/hotfixes [FModel/ViewModels/ApiEndpoints/DillyApiEndpoints.cs:11-60]().
*   **GitHubApiEndpoint**: Used by `UpdateViewModel` to fetch commit history and release assets for the "QA" update channel [FModel/ViewModels/UpdateViewModel.cs:40-57]().

### Backup & Update Integration
FModel integrates with external storage to provide version history and self-updates:
*   **Backup Manager**: Uses `DillyApiEndpoint` to fetch available `.fbkp` (FModel Backup) files [FModel/ViewModels/BackupManagerViewModel.cs:51-52](). It handles both creation (local) and downloading (remote) of these archives [FModel/ViewModels/BackupManagerViewModel.cs:62-99]().
*   **Auto-Updater**: Integrates `AutoUpdater.NET` within `FModelApiEndpoint` to check for new versions against the FModel API [FModel/ViewModels/ApiEndpoints/FModelApiEndpoint.cs:93-107]().

**Sources:** [FModel/ViewModels/ApiEndpointViewModel.cs:1-48](), [FModel/ViewModels/BackupManagerViewModel.cs:21-128](), [FModel/ViewModels/UpdateViewModel.cs:18-57]()

---

## External Libraries

For technical details on DLL loading and dependencies, see [External Libraries](#9.2).

FModel relies on several native libraries for performance-critical operations. These are managed primarily by `ApplicationViewModel`.

| Library | Functionality | Code Reference |
| :--- | :--- | :--- |
| **Oodle** | Proprietary UE decompression | `InitOodle()` in `ApplicationViewModel` |
| **Detex** | Texture decompression (BC1-BC7) | `InitDetex()` in `ApplicationViewModel` |
| **VgmStream** | Audio decoding for non-standard formats | `InitVgmStream()` in `ApplicationViewModel` |
| **LZ4** | Backup file compression | `LZ4Stream` in `BackupManagerViewModel` |

**Sources:** [FModel/ViewModels/ApplicationViewModel.cs:196-276](), [FModel/ViewModels/BackupManagerViewModel.cs:72-73]()

---

## Discord Integration

For implementation details on Rich Presence, see [Discord Integration](#9.3).

FModel features a `DiscordHandler` that integrates the `DiscordRPC` library to show the current game and asset count in the user's Discord profile [FModel/Services/DiscordService.cs:15-21]().

```mermaid
graph LR
    subgraph "DiscordService"
        Handler["DiscordHandler"]
    end
    
    subgraph "State Management"
        Presence["RichPresence Object"]
        Static["Static Assets (Logo/Verified)"]
    end
    
    Handler -->|"Initialize(gameName)"| Presence
    Handler -->|"UpdatePresence(viewModel)"| Presence
    Presence -->|"Details"| GameInfo["Game Name + Package Count"]
    Presence -->|"State"| LoadInfo["Loading Mode + Asset Count"]
    Presence -->|"Buttons"| Links["Join Discord / Support"]
```

**Sources:** [FModel/Services/DiscordService.cs:10-96]()

---

