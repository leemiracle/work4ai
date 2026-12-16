<!-- source: DeepWiki mcp.deepwiki.com · repo o3de/o3de · page 4 Asset Pipeline · fetched 2026-11-12 -->

# Asset Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AutomatedTesting/Gem/AssetProcessorGemConfig.setreg
- Code/Framework/AzFramework/AzFramework/Asset/Benchmark/BenchmarkCommands.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/ActionManagerSystemComponent.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/ActionManager/ActionManagerSystemComponent.h
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetDatabase/AssetDatabaseConnection.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/AssetDatabase/AssetDatabaseConnection.h
- Code/Framework/AzToolsFramework/AzToolsFramework/SQLite/SQLiteBoundColumnSet.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/SQLite/SQLiteBoundColumnSet.h
- Code/Framework/AzToolsFramework/AzToolsFramework/SQLite/SQLiteConnection.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/SQLite/SQLiteConnection.h
- Code/Framework/AzToolsFramework/AzToolsFramework/SQLite/SQLiteQuery.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/SQLite/SQLiteQuery.h
- Code/Framework/AzToolsFramework/AzToolsFramework/Slice/SliceDependencyBrowserComponent.cpp
- Code/Framework/AzToolsFramework/Tests/ActionManager/ActionManagerFixture.cpp
- Code/Framework/AzToolsFramework/Tests/ActionManager/ActionManagerFixture.h
- Code/Tools/AssetProcessor/AssetBuilder/AssetBuilderApplication.cpp
- Code/Tools/AssetProcessor/assetprocessor_static_files.cmake
- Code/Tools/AssetProcessor/assetprocessor_test_files.cmake
- Code/Tools/AssetProcessor/native/AssetDatabase/AssetDatabase.cpp
- Code/Tools/AssetProcessor/native/AssetDatabase/AssetDatabase.h
- Code/Tools/AssetProcessor/native/AssetManager/AssetCatalog.cpp
- Code/Tools/AssetProcessor/native/AssetManager/AssetCatalog.h
- Code/Tools/AssetProcessor/native/AssetManager/ControlRequestHandler.cpp
- Code/Tools/AssetProcessor/native/AssetManager/PathDependencyManager.cpp
- Code/Tools/AssetProcessor/native/AssetManager/PathDependencyManager.h
- Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp
- Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.h
- Code/Tools/AssetProcessor/native/assetprocessor.h
- Code/Tools/AssetProcessor/native/connection/connection.cpp
- Code/Tools/AssetProcessor/native/connection/connection.h
- Code/Tools/AssetProcessor/native/connection/connectionManager.cpp
- Code/Tools/AssetProcessor/native/connection/connectionManager.h
- Code/Tools/AssetProcessor/native/resourcecompiler/rcjob.cpp
- Code/Tools/AssetProcessor/native/resourcecompiler/rcjob.h
- Code/Tools/AssetProcessor/native/tests/ApplicationManagerTests.cpp
- Code/Tools/AssetProcessor/native/tests/ApplicationManagerTests.h
- Code/Tools/AssetProcessor/native/tests/AssetCatalog/AssetCatalogUnitTests.cpp
- Code/Tools/AssetProcessor/native/tests/AssetProcessorMessagesTests.cpp
- Code/Tools/AssetProcessor/native/tests/AssetProcessorTest.h
- Code/Tools/AssetProcessor/native/tests/BaseAssetProcessorTest.h
- Code/Tools/AssetProcessor/native/tests/MissingDependencyScannerTests.cpp
- Code/Tools/AssetProcessor/native/tests/PathDependencyManagerTests.cpp
- Code/Tools/AssetProcessor/native/tests/UnitTestUtilities.cpp
- Code/Tools/AssetProcessor/native/tests/UnitTestUtilities.h
- Code/Tools/AssetProcessor/native/tests/UuidManagerTests.cpp
- Code/Tools/AssetProcessor/native/tests/assetdatabase/AssetDatabaseTest.cpp
- Code/Tools/AssetProcessor/native/tests/assetmanager/AssetManagerTestingBase.cpp
- Code/Tools/AssetProcessor/native/tests/assetmanager/AssetManagerTestingBase.h
- Code/Tools/AssetProcessor/native/tests/assetmanager/AssetProcessorManagerTest.cpp
- Code/Tools/AssetProcessor/native/tests/assetmanager/AssetProcessorManagerTest.h
- Code/Tools/AssetProcessor/native/tests/assetmanager/InitialScanSkippingTests.cpp
- Code/Tools/AssetProcessor/native/tests/assetmanager/IntermediateAssetTests.cpp
- Code/Tools/AssetProcessor/native/tests/assetmanager/ModtimeScanningTests.cpp
- Code/Tools/AssetProcessor/native/tests/assetmanager/ModtimeScanningTests.h
- Code/Tools/AssetProcessor/native/tests/assetmanager/TestEventSignal.cpp
- Code/Tools/AssetProcessor/native/tests/assetscanner/AssetScannerTests.cpp
- Code/Tools/AssetProcessor/native/tests/platformconfiguration/platformconfigurationtests.cpp
- Code/Tools/AssetProcessor/native/tests/platformconfiguration/platformconfigurationtests.h
- Code/Tools/AssetProcessor/native/tests/resourcecompiler/RCJobTest.cpp
- Code/Tools/AssetProcessor/native/tests/utilities/assetUtilsTest.cpp
- Code/Tools/AssetProcessor/native/unittests/AssetProcessingStateDataUnitTests.cpp
- Code/Tools/AssetProcessor/native/unittests/AssetProcessorManagerUnitTests.cpp
- Code/Tools/AssetProcessor/native/unittests/AssetProcessorManagerUnitTests.h
- Code/Tools/AssetProcessor/native/utilities/ApplicationManager.cpp
- Code/Tools/AssetProcessor/native/utilities/ApplicationManager.h
- Code/Tools/AssetProcessor/native/utilities/ApplicationManagerBase.cpp
- Code/Tools/AssetProcessor/native/utilities/ApplicationManagerBase.h
- Code/Tools/AssetProcessor/native/utilities/BatchApplicationManager.cpp
- Code/Tools/AssetProcessor/native/utilities/BatchApplicationManager.h
- Code/Tools/AssetProcessor/native/utilities/GUIApplicationManager.cpp
- Code/Tools/AssetProcessor/native/utilities/GUIApplicationManager.h
- Code/Tools/AssetProcessor/native/utilities/PlatformConfiguration.cpp
- Code/Tools/AssetProcessor/native/utilities/PlatformConfiguration.h
- Code/Tools/AssetProcessor/native/utilities/ProductOutputUtil.cpp
- Code/Tools/AssetProcessor/native/utilities/ProductOutputUtil.h
- Code/Tools/AssetProcessor/native/utilities/UuidManager.cpp
- Code/Tools/AssetProcessor/native/utilities/UuidManager.h
- Code/Tools/AssetProcessor/native/utilities/assetUtils.cpp
- Code/Tools/AssetProcessor/native/utilities/assetUtils.h
- Code/Tools/AssetProcessor/testdata/config_regular/AssetProcessorPlatformConfig.setreg
- Code/Tools/AssetProcessor/testdata/config_regular_platform_scanfolder/AssetProcessorPlatformConfig.setreg
- Gems/AtomContent/Sponza/Registry/AssetProcessorPlatformConfig.setreg
- Registry/AssetProcessorPlatformConfig.setreg

</details>





The Asset Pipeline in O3DE is responsible for transforming source assets (such as 3D models, textures, scripts) into runtime-ready product assets. It provides asset discovery, dependency tracking, job management, and maintains a persistent database of asset relationships to support efficient, incremental builds and hot-reloading.

For information about asset authoring tools, see page [2] (Editor Core Systems). For runtime asset loading and catalog details, see page [3.2] (Atom Rendering System).

## Core Components

### AssetProcessorManager

The `AssetProcessorManager` class is the central coordinator for asset processing. It manages file monitoring, job scheduling, dependency resolution, and database updates. It is initialized within a `ThreadController` to ensure it runs on its own dedicated thread [Code/Tools/AssetProcessor/native/utilities/ApplicationManagerBase.cpp:152-158]().

**AssetProcessorManager Internal Structure**

```mermaid
graph TD
    subgraph "Queues and State"
        "m_filesToExamine[AZStd::deque<FileEntry>]"
        "m_activeFiles[QHash<QString, FileEntry>]"
        "m_jobEntries[QMap<JobRunKey, JobToProcessEntry>]"
        "m_jobRunKeyToJobInfoMap[AZStd::unordered_map<AZ::u64, JobInfo>]"
        "m_jobFingerprintMap[AZStd::unordered_map<JobIndentifier, AZ::u32>]"
    end

    subgraph "Managers"
        "m_pathDependencyManager[PathDependencyManager]"
        "m_sourceFileRelocator[SourceFileRelocator]"
        "m_excludedFolderCache[ExcludedFolderCache]"
        "m_uuidManager[UuidManager]"
    end

    subgraph "Database"
        "m_stateData[AZStd::shared_ptr<AssetDatabaseConnection>]"
    end

    "m_filesToExamine" --> "AssetProcessorManager"
    "m_activeFiles" --> "AssetProcessorManager"
    "m_jobEntries" --> "AssetProcessorManager"
    "AssetProcessorManager" --> "m_jobFingerprintMap"
    "AssetProcessorManager" --> "m_stateData"
    "AssetProcessorManager" --> "m_jobRunKeyToJobInfoMap"
    "AssetProcessorManager" --> "m_pathDependencyManager"
    "AssetProcessorManager" --> "m_sourceFileRelocator"
    "AssetProcessorManager" --> "m_excludedFolderCache"
    "AssetProcessorManager" --> "m_uuidManager"
```
Sources: [Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.h:97-101](), [Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:54-87](), [Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:95-120]()

**Key Methods:**
- `PopulateJobStateCache()` — Initializes internal maps from the database [Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:95-120]().
- `OnAssetScannerStatusChange()` — Resets file tracking state when a scan starts [Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:141-152]().
- `InitializeCacheRoot()` — Computes the project cache path using `AssetUtilities::ComputeProjectCacheRoot` [Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:130-139]().

For details on internals, see [Asset Processor Internals](#4.1).

### Asset Database Schema

The asset database, managed by `AssetDatabaseConnection`, stores the state and relationships of all assets, jobs, and dependencies using SQLite. The `AssetDatabaseConnection` class provides an interface to interact with the SQLite database [Code/Framework/AzToolsFramework/AzToolsFramework/AssetDatabase/AssetDatabaseConnection.h:19](). The database schema includes tables for `BuilderInfo`, `Files`, `Jobs`, `LegacySubIDs`, `MissingProductDependencies`, `ProductDependencies`, `Products`, `ScanFolders`, `SourceDependency`, `Sources`, `Stats`, and `dbinfo` [Code/Framework/AzToolsFramework/AzToolsFramework/AssetDatabase/AssetDatabaseConnection.cpp:35-48]().

**Asset Database Table Relationships**

```mermaid
erDiagram
    "ScanFolders" ||--o{ "Sources" : "contains"
    "Sources" ||--o{ "Jobs" : "processes"
    "Jobs" ||--o{ "Products" : "generates"
    "Products" ||--o{ "ProductDependencies" : "depends on"
    "Products" ||--o{ "LegacySubIDs" : "maps to"
    "Sources" ||--o{ "SourceDependency" : "references"

    "ScanFolders" {
        int ScanFolderID PK
        string ScanFolder
        string DisplayName
        string PortableKey
        int IsRoot
    }
    "Sources" {
        int SourceID PK
        int ScanFolderPK FK
        string SourceName
        blob SourceGuid
        string AnalysisFingerprint
    }
    "Jobs" {
        int JobID PK
        int SourcePK FK
        string JobKey
        int Fingerprint
        string Platform
        blob BuilderGuid
        int Status
        int JobRunKey
    }
    "Products" {
        int ProductID PK
        int JobPK FK
        string ProductName
        int SubID
        blob AssetType
        int Hash
        int Flags
    }
    "LegacySubIDs" {
        int LegacySubID PK
        int ProductPK FK
        int SubID
    }
    "ProductDependencies" {
        int ProductDependencyID PK
        int ProductPK FK
        blob DependencySourceGuid
        int DependencySubID
        string Platform
        int DependencyFlags
        string UnresolvedPath
        int UnresolvedDependencyType
    }
    "SourceDependency" {
        int SourceDependencyID PK
        blob BuilderGuid
        blob SourceGuid
        string DependsOnSource
        string SubIds
        int TypeOfDependency
        int FromAssetId
    }
```
Sources: [Code/Framework/AzToolsFramework/AzToolsFramework/AssetDatabase/AssetDatabaseConnection.cpp:35-48](), [Code/Tools/AssetProcessor/native/AssetDatabase/AssetDatabase.cpp:31-183](), [Code/Framework/AzToolsFramework/AzToolsFramework/AssetDatabase/AssetDatabaseConnection.h:19]()

### Asset Processing Workflow

Assets move through a multi-stage pipeline from discovery to product asset generation. The `AssetProcessorManager` orchestrates this workflow, starting from file changes detected by the `AssetScanner` and `FileWatcher`. When a file is added or modified, `AssetProcessorManager::AssessFilesFromScanner` is called, which then calls `AssetProcessorManager::AssessAddedFile` and `AssetProcessorManager::AssessFileInternal` to determine if the source asset needs processing [Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:141-152](). If processing is required, `AssetProcessorManager::ProcessBuilders` is invoked to query registered builders for `CreateJobs` requests. These jobs are then analyzed by `AssetProcessorManager::AnalyzeJob` and queued for processing. The `RCController` picks up these jobs and executes `RCJob::DoWork`, which in turn calls `AssetBuilderSDK::ProcessJob` to generate product assets. Finally, `AssetProcessorManager::AssetProcessed` and `AssetProcessorManager::AssetProcessed_Impl` update the database and notify the `AssetCatalog` [Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:150-160]().

**Asset Processing Flow with Code Entities**

```mermaid
flowchart TD
    "FileAdded[File Added/Modified]" --> "AssessFilesFromScanner[AssetProcessorManager::AssessFilesFromScanner]"
    "AssessFilesFromScanner" --> "AssessAddedFile[AssetProcessorManager::AssessAddedFile]"
    "AssessAddedFile" --> "AssessFileInternal[AssetProcessorManager::AssessFileInternal]"
    "AssessFileInternal" --> "CheckSource[AssetProcessorManager::CheckSource]"
    "CheckSource" --> "ProcessBuilders[AssetProcessorManager::ProcessBuilders]"
    "ProcessBuilders" --> "CreateJobs[AssetBuilderSDK::CreateJobs]"
    "CreateJobs" --> "AnalyzeJob[AssetProcessorManager::AnalyzeJob]"
    "AnalyzeJob" --> "ProcessFilesToExamineQueue[AssetProcessorManager::ProcessFilesToExamineQueue]"
    "ProcessFilesToExamineQueue" --> "AssetToProcess[Signal: AssetToProcess]"
    "AssetToProcess" --> "JobSubmitted[RCController::JobSubmitted]"
    "JobSubmitted" --> "RCJob_DoWork[RCJob::DoWork]"
    "RCJob_DoWork" --> "ProcessJob[AssetBuilderSDK::ProcessJob]"
    "ProcessJob" --> "AssetProcessed[AssetProcessorManager::AssetProcessed]"
    "AssetProcessed" --> "AssetProcessed_Impl[AssetProcessorManager::AssetProcessed_Impl]"
    "AssetProcessed_Impl" --> "UpdateDatabase[Database Update via m_stateData]"
    "UpdateDatabase" --> "OnAssetMessage[AssetCatalog::OnAssetMessage]"
    "OnAssetMessage" --> "SendAssetMessage[Signal: SendAssetMessage]"
```
Sources: [Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:75-85](), [Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.h:145-173]()

Key workflow features:
- **Fingerprinting**: Uses `m_jobFingerprintMap` and file hashes to determine if processing is needed [Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:116]().
- **Dependency Resolution**: `PathDependencyManager` tracks source and product dependencies for correct build order [Code/Tools/AssetProcessor/native/AssetManager/assetProcessorManager.cpp:76-78]().
- **Incremental Processing**: Only processes assets when their inputs or dependencies have changed.

### UUID Management

The `UuidManager` handles the generation and lookup of canonical and legacy UUIDs for source assets. It implements the `IUuidRequests` interface [Code/Tools/AssetProcessor/native/utilities/UuidManager.h:26]().

| Function | Description |
| :--- | :--- |
| `GetUuid` | Returns the canonical UUID for a source asset, creating a `.assetinfo` metadata file if needed [Code/Tools/AssetProcessor/native/utilities/UuidManager.h:34](). |
| `GetLegacyUuids` | Returns path-based UUIDs used in older versions of the engine [Code/Tools/AssetProcessor/native/utilities/UuidManager.h:36](). |
| `FindFilesByUuid` | Reverse lookup to find source files matching a specific UUID [Code/Tools/AssetProcessor/native/utilities/UuidManager.h:42](). |
| `EnableGenerationForTypes` | Configures which file extensions trigger random UUID generation vs path-based legacy UUIDs [Code/Tools/AssetProcessor/native/utilities/UuidManager.h:62](). |

Sources: [Code/Tools/AssetProcessor/native/utilities/UuidManager.h:26-69](), [Code/Tools/AssetProcessor/native/tests/UuidManagerTests.cpp:86-97]()

For more details, see [Asset Processor Internals](#4.1).

### Builder Integration

Asset builders are modules that convert source files to product assets. Builders register with the pipeline using `AssetBuilderDesc`. The `ApplicationManagerBase` initializes the `AssetProcessorManager` and connects signals for builder registration [Code/Tools/AssetProcessor/native/utilities/ApplicationManagerBase.cpp:150-160]().

**Builder Registration and Execution Flow**

```mermaid
graph TD
    "AssetBuilderBus[AssetBuilderSDK::AssetBuilderBus]" --> "AssetBuilderDesc[AssetBuilderSDK::AssetBuilderDesc]"
    "AssetBuilderDesc" --> "FilePatternMatcher[AssetBuilderSDK::FilePatternMatcher]"
    "FilePatternMatcher" --> "BuilderInfoHandler[BuilderInfoHandler]"
    "BuilderInfoHandler" --> "ProcessBuilders[AssetProcessorManager::ProcessBuilders]"

    "ProcessBuilders" --> "CreateJobsRequest[AssetBuilderSDK::CreateJobsRequest]"
    "CreateJobsRequest" --> "CreateJobsResponse[AssetBuilderSDK::CreateJobsResponse]"
    "CreateJobsResponse" --> "JobDescriptor[AssetBuilderSDK::JobDescriptor]"
    "JobDescriptor" --> "RCJob_DoWork[RCJob::DoWork]"

    "RCJob_DoWork" --> "ProcessJobRequest[AssetBuilderSDK::ProcessJobRequest]"
    "ProcessJobRequest" --> "ProcessJobResponse[AssetBuilderSDK::ProcessJobResponse]"
    "ProcessJobResponse" --> "JobProduct[AssetBuilderSDK::JobProduct]"
```
Sources: [Code/Tools/AssetProcessor/native/utilities/ApplicationManagerBase.cpp:150-160](), [Code/Tools/AssetProcessor/AssetBuilderSDK/AssetBuilderSDK/AssetBuilderSDK.h:15-27]()

Key builder concepts:
- **CreateJobs**: Invoked to determine how many sub-jobs a source file requires (e.g., different platforms or LODs).
- **ProcessJob**: The actual transformation logic.
- **Fingerprinting**: Builders provide a version UUID; if the builder version changes, all associated assets are reprocessed.

For details on builder interfaces and scene processing pipelines, see [Asset Builder SDK and Scene Processing](#4.2).

### Asset Catalog Integration

The `AssetCatalog` maintains runtime-accessible metadata and serves as the bridge between the Asset Pipeline and the runtime system.

- **Dirty State**: The catalog tracks changes via `m_catalogIsDirty` and saves to disk periodically [Code/Tools/AssetProcessor/native/AssetManager/AssetCatalog.cpp:90-94]().
- **Preload Dependencies**: It validates `PreLoad` behaviors to ensure dependent assets are available before the parent asset is ready [Code/Tools/AssetProcessor/native/AssetManager/AssetCatalog.cpp:108-118]().
- **Platform Filtering**: Catalogs are maintained per-platform based on enabled platforms in `m_platformConfig` [Code/Tools/AssetProcessor/native/AssetManager/AssetCatalog.cpp:33-43]().

Sources: [Code/Tools/AssetProcessor/native/AssetManager/AssetCatalog.cpp:27-63](), [Code/Tools/AssetProcessor/native/AssetManager/AssetCatalog.cpp:74-124]()

---

