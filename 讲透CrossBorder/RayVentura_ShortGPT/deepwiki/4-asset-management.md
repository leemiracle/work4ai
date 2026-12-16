<!-- source: DeepWiki mcp.deepwiki.com · repo RayVentura/ShortGPT · page 4 Asset Management · fetched 2026-11-17 -->

# Asset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui/ui_tab_asset_library.py](gui/ui_tab_asset_library.py)
- [shortGPT/config/asset_db.py](shortGPT/config/asset_db.py)

</details>



## Purpose and Scope

The Asset Management system in ShortGPT is responsible for handling media resources used in automated content creation. It provides a unified interface for managing, retrieving, and using various media assets including videos, images, audio files, and background music. This system allows users to maintain a library of assets that can be reused across multiple content generation projects.

For information about using assets within the content generation process, see [Content Engine System](#2).

Sources: [shortGPT/config/asset_db.py:27-41]()

## Asset Management Architecture

The Asset Management system consists of two main components:

1. **AssetDatabase** - Core class that manages asset metadata and provides access methods
2. **Asset Library UI** - User interface for interacting with the asset database

```mermaid
graph TD
    subgraph "Asset Management System"
        AssetLibraryUI["Asset Library UI"] --> AssetDatabase["AssetDatabase"]
        AssetDatabase --> LocalAssets["Local Assets Collection"]
        AssetDatabase --> RemoteAssets["Remote Assets Collection"]
        
        LocalAssets --> FileSystem["File System (public/ directory)"]
        RemoteAssets --> ExternalSources["External Sources (YouTube)"]
    end
    
    ContentEngines["Content Engines"] --> AssetDatabase
    EditingFramework["Editing Framework"] --> AssetDatabase
```

Sources: [shortGPT/config/asset_db.py:27-41](), [gui/ui_tab_asset_library.py:12-20]()

## Asset Types and Classification

Assets in ShortGPT are categorized using the `AssetType` enum, which provides a standardized way to classify media resources:

```mermaid
classDiagram
    class AssetType {
        VIDEO
        AUDIO
        IMAGE
        BACKGROUND_MUSIC
        BACKGROUND_VIDEO
        OTHER
    }
```

The system automatically classifies assets based on their file extensions:

| Asset Type | File Extensions |
|------------|----------------|
| Video | .mp4, .mkv, .flv, .avi, .mov, .wmv, .webm, .m4v |
| Audio | .mp3, .m4a, .wav, .flac, .aac, .ogg, .wma, .opus |
| Image | .jpg, .jpeg, .png, .gif, .bmp, .svg, .webp |
| Background Music | Same as Audio |
| Background Video | Same as Video |
| Other | Any other extension |

Sources: [shortGPT/config/asset_db.py:13-25](), [shortGPT/config/asset_db.py:171-195]()

## Asset Storage System

The AssetDatabase maintains two separate collections for assets:

1. **Local Assets** - Media files stored on the local file system
2. **Remote Assets** - References to external media (primarily YouTube videos)

```mermaid
graph TD
    subgraph "AssetDatabase"
        addLocal["add_local_asset()"] --> localDB["local_assets (TinyMongoDocument)"]
        addRemote["add_remote_asset()"] --> remoteDB["remote_assets (TinyMongoDocument)"]
        getAsset["get_asset_link()"] --> assetResolution["Asset Resolution Logic"]
        
        assetResolution -- "Local asset" --> localPath["Return local file path"]
        assetResolution -- "Remote asset" --> remoteURL["Process and return URL"]
        assetResolution -- "YouTube audio" --> downloadAudio["Download audio and return path"]
    end
    
    localDB --> localFS["File System (public/ directory)"]
    remoteDB --> youtube["YouTube URLs"]
```

Sources: [shortGPT/config/asset_db.py:33-46](), [shortGPT/config/asset_db.py:52-70]()

## Asset Database Operations

The `AssetDatabase` class provides several key operations for managing assets:

### Adding Assets

Assets can be added to the database in two ways:

1. **Local assets** - Files stored in the filesystem, typically in the `public/` directory
2. **Remote assets** - URLs to external resources, primarily YouTube videos

```mermaid
sequenceDiagram
    participant Client
    participant AssetDB as "AssetDatabase"
    participant FileSystem
    
    Client->>AssetDB: add_local_asset(name, asset_type, path)
    AssetDB->>AssetDB: local_assets._save({name: metadata})
    
    Client->>AssetDB: add_remote_asset(name, asset_type, url)
    AssetDB->>AssetDB: remote_assets._save({name: metadata})
    
    Client->>AssetDB: sync_local_assets()
    AssetDB->>FileSystem: Scan public/ directory
    FileSystem-->>AssetDB: File list
    AssetDB->>AssetDB: Add missing assets to database
```

Sources: [shortGPT/config/asset_db.py:52-70](), [shortGPT/config/asset_db.py:108-119]()

### Retrieving Assets

When an asset is requested by name, the database determines its location and returns the appropriate link:

```mermaid
flowchart TD
    Start["get_asset_link(key)"] --> CheckLocal["Check if asset exists in local_assets"]
    
    CheckLocal -- "Yes" --> UpdateLocalTS["Update timestamp"]
    UpdateLocalTS --> ReturnLocalPath["Return local file path"]
    
    CheckLocal -- "No" --> CheckRemote["Check if asset exists in remote_assets"]
    CheckRemote -- "Yes" --> UpdateRemoteTS["Update timestamp"]
    UpdateRemoteTS --> CheckYouTube["Check if asset is from YouTube"]
    
    CheckYouTube -- "Yes" --> CheckAudio["Check if asset is audio"]
    CheckAudio -- "Yes" --> DownloadAudio["Download YouTube audio"]
    DownloadAudio --> ReturnAudioPath["Return audio file path"]
    
    CheckAudio -- "No" --> CheckExpired["Check if URL is expired"]
    CheckExpired -- "Not expired" --> ReturnCachedURL["Return cached URL"]
    CheckExpired -- "Expired" --> UpdateURL["Update YouTube URL"]
    UpdateURL --> ReturnNewURL["Return new URL"]
    
    CheckYouTube -- "No" --> ReturnDirectURL["Return direct URL"]
    
    CheckRemote -- "No" --> RaiseError["Raise ValueError"]
```

Sources: [shortGPT/config/asset_db.py:121-137](), [shortGPT/config/asset_db.py:197-341]()

### Removing Assets

Assets can be removed from the database, and for local assets, the associated file is also deleted:

```mermaid
flowchart TD
    Start["remove_asset(name)"] --> CheckLocal["Check if asset exists in local_assets"]
    
    CheckLocal -- "Yes" --> CheckRequired["Check if asset is required"]
    CheckRequired -- "Not required" --> DeleteFile["Delete file from filesystem"]
    DeleteFile --> RemoveFromLocal["Remove from local_assets"]
    
    CheckRequired -- "Required" --> Skip["Skip deletion"]
    
    CheckLocal -- "No" --> CheckRemote["Check if asset exists in remote_assets"]
    CheckRemote -- "Yes" --> RemoveFromRemote["Remove from remote_assets"]
    
    CheckRemote -- "No" --> RaiseError["Raise ValueError"]
```

Sources: [shortGPT/config/asset_db.py:72-79](), [shortGPT/config/asset_db.py:157-170]()

## Asset Library User Interface

The Asset Library UI provides a user-friendly interface for managing assets:

```mermaid
graph TD
    subgraph "Asset Library UI"
        AddSection["Asset Addition Section"] --> RemoteFlow["Add YouTube Assets"]
        AddSection --> LocalFlow["Add Local Assets"]
        
        BrowseSection["Asset Browsing Section"] --> AssetList["Asset Dataframe"]
        AssetList --> PreviewPanel["Asset Preview"]
        
        DeleteButton["Delete Button"] --> RemoveAsset["Asset Removal"]
    end
    
    RemoteFlow --> AssetDatabase["AssetDatabase.add_remote_asset()"]
    LocalFlow --> FileUpload["File Upload"]
    FileUpload --> AssetDatabase["AssetDatabase.add_local_asset()"]
    
    AssetList --> GetAssets["AssetDatabase.get_df()"]
    RemoveAsset --> RemoveAssetDB["AssetDatabase.remove_asset()"]
```

The UI is divided into two main sections:

1. **Asset Addition** - Allows users to add new assets from YouTube or local files
2. **Asset Browsing** - Displays existing assets with preview capabilities

Sources: [gui/ui_tab_asset_library.py:16-59]()

## YouTube Asset Handling

The Asset Management system provides special handling for YouTube assets:

1. For audio assets (like background music), the system downloads the audio from YouTube and stores it locally
2. For video assets, the system caches the YouTube URL and refreshes it when it expires
3. The system tracks asset duration for both local and remote assets

```mermaid
flowchart TD
    GetYouTubeAsset["_get_youtube_asset_link(key, asset)"] --> CheckType["Check asset type"]
    
    CheckType -- "Audio/Music" --> DownloadAudio["Download YouTube audio"]
    DownloadAudio --> SaveLocal["Save to local_assets"]
    SaveLocal --> ReturnLocalPath["Return local file path"]
    
    CheckType -- "Video" --> CheckURL["Check for cached URL"]
    CheckURL -- "Has valid URL" --> ReturnCachedURL["Return cached URL"]
    
    CheckURL -- "No valid URL" --> UpdateDuration["Update YouTube asset duration"]
    UpdateDuration --> ReturnNewURL["Return new URL"]
```

Sources: [shortGPT/config/asset_db.py:312-341](), [shortGPT/config/asset_db.py:290-309]()

## Integration with Content Pipeline

The Asset Management system integrates with the content creation pipeline by providing assets to Content Engines and the Editing Framework:

```mermaid
flowchart LR
    subgraph "Content Creation Pipeline"
        ContentEngine["Content Engine"] --> ScriptGen["Script Generation"]
        ContentEngine --> AssetCollection["Asset Collection"]
        ContentEngine --> EditingStep["Editing Process"]
        
        AssetCollection --> GetAssets["Request Assets by Name"]
    end
    
    GetAssets --> AssetDatabase["AssetDatabase.get_asset_link()"]
    
    AssetDatabase --> ResolveAsset["Resolve Asset Location"]
    ResolveAsset --> ReturnLink["Return Asset Link"]
    
    ReturnLink --> EditingStep
```

This integration allows content engines to reference assets by name without needing to know their storage details or handle YouTube URL management.

Sources: [shortGPT/config/asset_db.py:121-136]()

## Data Structure

Asset metadata is stored in a JSON-based database using the `TinyMongoDocument` class. Each asset entry contains the following information:

| Field | Description |
|-------|-------------|
| type | Asset type (video, audio, image, etc.) |
| path/url | File path (local) or URL (remote) |
| ts | Timestamp of last access |
| duration | For audio/video assets, the duration in seconds (if available) |
| remote_url | For YouTube assets, the cached direct URL (base64 encoded) |

Sources: [shortGPT/config/asset_db.py:37-46](), [shortGPT/config/asset_db.py:53-69]()

## Key Components and Files

The Asset Management system is primarily implemented in these files:

1. `shortGPT/config/asset_db.py` - Contains the `AssetDatabase` class and `AssetType` enum
2. `gui/ui_tab_asset_library.py` - Implements the Asset Library UI

Together, these components provide a robust system for managing media assets used in automated content creation.

Sources: [shortGPT/config/asset_db.py](), [gui/ui_tab_asset_library.py]()

---

