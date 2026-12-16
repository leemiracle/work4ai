<!-- source: DeepWiki mcp.deepwiki.com · repo lgsvl/simulator · page 6 Asset Management · fetched 2026-11-19 -->

# Asset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Assets/Scripts/Api/Commands/GetAPIVersion.cs](Assets/Scripts/Api/Commands/GetAPIVersion.cs)
- [Assets/Scripts/Api/Commands/GetAPIVersion.cs.meta](Assets/Scripts/Api/Commands/GetAPIVersion.cs.meta)
- [Assets/Scripts/Controllers/SensorsController.cs](Assets/Scripts/Controllers/SensorsController.cs)
- [Assets/Scripts/Database/Services/ISimulationService.cs](Assets/Scripts/Database/Services/ISimulationService.cs)
- [Assets/Scripts/Database/Services/SimulationService.cs](Assets/Scripts/Database/Services/SimulationService.cs)
- [Assets/Scripts/Editor/Build.cs](Assets/Scripts/Editor/Build.cs)
- [Assets/Scripts/Sensors/Postprocessing/DefaultPostprocessingAttribute.cs](Assets/Scripts/Sensors/Postprocessing/DefaultPostprocessingAttribute.cs)
- [Assets/Scripts/Sensors/Postprocessing/DefaultPostprocessingAttribute.cs.meta](Assets/Scripts/Sensors/Postprocessing/DefaultPostprocessingAttribute.cs.meta)
- [Assets/Scripts/Sensors/SensorBase.cs](Assets/Scripts/Sensors/SensorBase.cs)
- [Assets/Scripts/Utilities/BundleConfig.cs](Assets/Scripts/Utilities/BundleConfig.cs)
- [Assets/Scripts/Utilities/CustomAttributes.cs](Assets/Scripts/Utilities/CustomAttributes.cs)
- [Assets/Scripts/Utilities/Manifest.cs](Assets/Scripts/Utilities/Manifest.cs)
- [Assets/Scripts/Utilities/SensorTypes.cs](Assets/Scripts/Utilities/SensorTypes.cs)
- [Assets/Scripts/Utilities/TaskProgressManager.cs](Assets/Scripts/Utilities/TaskProgressManager.cs)
- [Assets/Scripts/Utilities/TaskProgressManager.cs.meta](Assets/Scripts/Utilities/TaskProgressManager.cs.meta)
- [Assets/Scripts/Web/DownloadManager.cs](Assets/Scripts/Web/DownloadManager.cs)
- [Assets/Scripts/Web/WebUtilities.cs](Assets/Scripts/Web/WebUtilities.cs)

</details>



This document provides a technical overview of the asset management system in the SVL Simulator. The system handles the acquisition, storage, loading, and lifecycle of assets such as vehicles, environments, sensors, and other simulator components. It serves as the foundation for making simulation content available to the runtime environment.

For information about specific asset types, see their respective documentation pages: [Sensor System](#4), [Map System](#3), [Bridge System](#5.1).

## Asset System Architecture

The asset management system consists of several key components that work together to provide assets to the simulator:

```mermaid
graph TD
    subgraph "Asset Management System"
        DownloadMgr["DownloadManager"]
        BundleConfig["BundleConfig"]
        WebUtil["WebUtilities"]
        AssetDB["AssetService/Database"]
        TaskProgress["TaskProgressManager"]
        Manifest["Manifest"]
    end
    
    subgraph "External Resource"
        CloudAPI["Cloud Asset Service"]
    end
    
    subgraph "Local Storage"
        Vehicles["Vehicles/"]
        Environments["Environments/"]
        Sensors["Sensors/"]
        NPCs["NPCs/"]
        Bridges["Bridges/"]
        Others["Other Asset Types"]
    end
    
    subgraph "Simulator Components"
        Loader["Loader"]
        SensorCtrl["SensorsController"]
        SimManager["SimulatorManager"]
    end
    
    CloudAPI --> DownloadMgr
    DownloadMgr --> TaskProgress
    DownloadMgr --> WebUtil
    WebUtil --> Vehicles
    WebUtil --> Environments
    WebUtil --> Sensors
    WebUtil --> NPCs
    WebUtil --> Bridges
    WebUtil --> Others
    BundleConfig --> DownloadMgr
    DownloadMgr --> AssetDB
    
    Loader --> DownloadMgr
    SensorCtrl --> DownloadMgr
    SimManager --> DownloadMgr
```

Sources: [Assets/Scripts/Web/DownloadManager.cs](), [Assets/Scripts/Utilities/BundleConfig.cs](), [Assets/Scripts/Web/WebUtilities.cs](), [Assets/Scripts/Utilities/TaskProgressManager.cs]()

## Asset Types and Bundle Configuration

The SVL Simulator organizes assets into distinct bundle types defined in the `BundleConfig` class:

```mermaid
classDiagram
    class BundleConfig {
        +enum BundleTypes
        +Dictionary~BundleTypes,string~ Versions
        +string ExternalBase
        +string singularOf(BundleTypes)
        +string pluralOf(BundleTypes)
    }
    
    class BundleTypes {
        Vehicle
        Environment
        Sensor
        Controllable
        NPC
        Bridge
        Pedestrian
        API
    }
    
    BundleConfig --> BundleTypes
```

Each asset type has an associated version identifier to ensure compatibility between assets and the simulator:

| Asset Type | Version Identifier |
|------------|-------------------|
| Vehicle | com.svlsimulator.7 |
| Environment | com.svlsimulator.5 |
| Sensor | com.svlsimulator.6 |
| Controllable | com.svlsimulator.3 |
| NPC | com.svlsimulator.3 |
| Bridge | com.svlsimulator.4 |
| Pedestrian | com.svlsimulator.3 |
| API | com.svlsimulator.0 |

Sources: [Assets/Scripts/Utilities/BundleConfig.cs:16-39]()

## Asset Manifest

Each asset bundle contains a manifest that describes its contents. The manifest includes metadata like name, type, GUID, and various parameters depending on the asset type:

```mermaid
classDiagram
    class Manifest {
        +string assetName
        +string assetType
        +string assetGuid
        +string assetFormat
        +double[] mapOrigin
        +double[] baseLink
        +string description
        +string fmuName
        +Dictionary~string,object~ attachments
        +List~SensorParam~ sensorParams
        +string[] bridgeDataTypes
        +string[] supportedBridgeTypes
        +string bridgeType
    }
    
    class SensorParam {
        +string Name
        +string Type
        +object DefaultValue
        +string[] Values
        +float? Min
        +float? Max
        +string Unit
    }
    
    class HdMaps {
        +string apollo50
        +string autoware
        +string lanelet2
        +string opendrive
    }
    
    Manifest --> SensorParam : contains for sensors
    Manifest --> HdMaps : contains for maps
```

Sources: [Assets/Scripts/Utilities/Manifest.cs](), [Assets/Scripts/Utilities/SensorTypes.cs:26-35]()

## Download Manager

The `DownloadManager` is responsible for retrieving assets from remote sources. It exposes a `GetAsset` method that other components use to request assets:

```mermaid
sequenceDiagram
    participant Component as Simulator Component
    participant DM as DownloadManager
    participant AS as AssetService
    participant WU as WebUtilities
    participant Cloud as Cloud Service
    participant TPM as TaskProgressManager
    
    Component->>DM: GetAsset(type, assetGuid)
    DM->>AS: Get(assetGuid)
    
    alt Asset exists locally
        AS-->>DM: AssetModel
        DM-->>Component: AssetModel
    else Asset not found locally
        AS-->>DM: null
        DM->>WU: GenerateLocalPath(assetGuid, type)
        WU-->>DM: localPath
        DM->>DM: Create Download task
        DM->>TPM: AddTask(download)
        DM->>Cloud: Request asset
        loop Until download completes
            Cloud-->>DM: Stream data
            DM->>TPM: Update progress
            TPM-->>Component: Progress callback
        end
        DM->>AS: Add(new AssetModel)
        DM-->>Component: AssetModel
    end
```

The `Download` class implements the `IProgressTask` interface to provide progress tracking for asset downloads:

```csharp
public static Task<AssetModel> GetAsset(BundleConfig.BundleTypes type, string assetGuid, string name = null,
    IProgress<Tuple<string, float>> progressCallback = null)
{
    var assetService = new AssetService();
    var found = assetService.Get(assetGuid);
    if (found != null && File.Exists(found.LocalPath))
    {
        return Task.FromResult(found); // Return existing asset
    }
    
    // Download the asset
    string localPath = WebUtilities.GenerateLocalPath(assetGuid, type);
    Uri uri = new Uri(Config.CloudUrl + "/api/v1/assets/download/bundle/" + assetGuid);
    // ...
}
```

Sources: [Assets/Scripts/Web/DownloadManager.cs:122-204]()

### Download Queue Management

The `DownloadManager` maintains a queue of download tasks and processes them sequentially:

```csharp
static ConcurrentQueue<Download> downloads = new ConcurrentQueue<Download>();
static WebClient client;

static async void ManageDownloads()
{
    while (true)
    {
        if (downloads.TryDequeue(out Download download))
        {
            if (download.valid)
            {
                currentUrl = download.uri.OriginalString;
                await DownloadFile(download);
            }
            else
            {
                download.Cancelled();
            }
        }
        else
        {
            await Task.Delay(1000);
        }
    }
}
```

Sources: [Assets/Scripts/Web/DownloadManager.cs:232-254]()

## Local Asset Storage

Assets are stored locally with paths generated based on their type and GUID:

```csharp
public static string GenerateLocalPath(string assetGuid, BundleConfig.BundleTypes type)
{
    string directoryPath = Path.Combine(Config.PersistentDataPath, BundleConfig.pluralOf(type));
    if (!Directory.Exists(directoryPath))
    {
        Directory.CreateDirectory(directoryPath);
    }

    return Path.Combine(directoryPath, assetGuid);
}
```

This creates a directory structure like:
```
Config.PersistentDataPath/
├── Vehicles/
│   ├── <asset-guid-1>
│   └── <asset-guid-2>
├── Environments/
│   └── <asset-guid-3>
├── Sensors/
│   └── <asset-guid-4>
└── ...
```

Sources: [Assets/Scripts/Web/WebUtilities.cs]()

## Database Integration

The asset manager uses a database to track downloaded assets. Each asset is represented by an `AssetModel` with the following structure:

```csharp
var model = new AssetModel()
{
    AssetGuid = assetGuid,
    Type = typeString,
    Name = name,
    LocalPath = localPath,
    DateAdded = DateTime.UtcNow.ToString()
};
assetService.Add(model);
```

The `AssetService` provides methods to retrieve, add, and manage asset records in the database.

Sources: [Assets/Scripts/Web/DownloadManager.cs:175-187]()

## Asset Building Process

Assets are built using the `Build` class in the editor, which:
1. Creates asset bundles for different platforms (Windows, Linux)
2. Generates a manifest file with asset metadata
3. Includes necessary textures, scripts, and other dependencies
4. Exports additional data like HD map files for environments

Here's a simplified overview of the build process for an asset:

```mermaid
graph TD
    subgraph "Build Process"
        DetectAssets["Detect Assets"]
        PrepareManifest["Prepare Manifest"]
        BuildAssetBundles["Build Asset Bundles"]
        ExportAttachments["Export Attachments"]
        CreateZip["Create ZIP Archive"]
    end
    
    DetectAssets --> PrepareManifest
    PrepareManifest --> BuildAssetBundles
    BuildAssetBundles --> ExportAttachments
    ExportAttachments --> CreateZip
    
    subgraph "Asset Bundle Output"
        MainAsset["Main Asset Bundle"]
        TextureAsset["Texture Asset Bundle"]
        DLLFiles["Script DLLs"]
        ManifestFile["Manifest.json"]
        AttachmentFiles["Attachments"]
    end
    
    BuildAssetBundles --> MainAsset
    BuildAssetBundles --> TextureAsset
    BuildAssetBundles --> DLLFiles
    PrepareManifest --> ManifestFile
    ExportAttachments --> AttachmentFiles
```

Sources: [Assets/Scripts/Editor/Build.cs]()

## Integration with Simulator Components

The Asset Management system integrates with several simulator components:

### Sensor System Integration

The `SensorsController` loads sensor assets as plugins:

```csharp
var dir = Path.Combine(Config.PersistentDataPath, "Sensors");
var vfs = VfsEntry.makeRoot(dir);
Config.CheckDir(vfs.GetChild(item.Plugin.AssetGuid), Config.LoadSensorPlugin);
if (Config.SensorTypeLookup.ContainsKey(item.Plugin.AssetGuid))
{
    prefab = Config.SensorTypeLookup[item.Plugin.AssetGuid]?.gameObject;
}
```

Sources: [Assets/Scripts/Controllers/SensorsController.cs:223-229]()

### Loader Integration

The `Loader` class uses the Asset Management system to load assets for simulation:

```csharp
// Example of loading a map asset
var mapAsset = await DownloadManager.GetAsset(
    BundleConfig.BundleTypes.Environment, 
    mapAssetGuid,
    mapName,
    ProgressCallback
);
```

When sensors are configured, they may reference asset GUIDs that need to be downloaded:

```csharp
// Instantiating sensors that reference assets
private void InstantiateSensors(SensorData[] sensors)
{
    // For each sensor configuration
    foreach (var item in sensors)
    {
        // If the sensor references a plugin asset
        if (item.Plugin?.AssetGuid != null)
        {
            // Get the sensor prefab from the asset system
            prefab = Config.SensorTypeLookup[item.Plugin.AssetGuid]?.gameObject;
        }
        // ...
    }
}
```

Sources: [Assets/Scripts/Controllers/SensorsController.cs:182-268]()

## Asset Loading Flow

The complete flow of an asset from request to usage:

```mermaid
graph TD
    subgraph "Asset Request"
        RequestAsset["Component requests asset"]
        CheckLocal["Check local database"]
    end
    
    subgraph "Asset Acquisition"
        DownloadAsset["Download asset from cloud"]
        StoreLocally["Store in local filesystem"]
        RegisterInDB["Register in database"]
    end
    
    subgraph "Asset Loading"
        LoadAssetBundle["Load asset bundle"]
        InstantiatePrefab["Instantiate prefab/asset"]
        ConfigureComponent["Configure component"]
    end
    
    RequestAsset --> CheckLocal
    
    CheckLocal -->|"Not found"| DownloadAsset
    CheckLocal -->|"Found"| LoadAssetBundle
    
    DownloadAsset --> StoreLocally
    StoreLocally --> RegisterInDB
    RegisterInDB --> LoadAssetBundle
    
    LoadAssetBundle --> InstantiatePrefab
    InstantiatePrefab --> ConfigureComponent
```

Sources: [Assets/Scripts/Web/DownloadManager.cs](), [Assets/Scripts/Controllers/SensorsController.cs]()

## Conclusion

The Asset Management system provides a robust mechanism for handling the various assets required by the SVL Simulator. Through a combination of remote downloads, local storage, database tracking, and integration with other simulator systems, it ensures that the necessary resources are available when needed for simulation.

---

