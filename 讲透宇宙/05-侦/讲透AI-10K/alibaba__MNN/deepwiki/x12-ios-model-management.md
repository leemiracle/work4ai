<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/MNN · extra page iOS Model Management · fetched 2026-11-19 -->

# iOS Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Models/LLMChatImage.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Models/LLMChatImage.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Services/ModelConfigManager.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Services/ModelConfigManager.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Views/ModelSettingsView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Views/ModelSettingsView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Views/ParameterSliderView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Views/ParameterSliderView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/ChatHistory/Models/ChatHistory.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/ChatHistory/Models/ChatHistory.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/ChatHistory/Services/ChatHistoryDatabase.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/ChatHistory/Services/ChatHistoryDatabase.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/ChatHistory/Services/ChatHistoryFileManager.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/ChatHistory/Services/ChatHistoryFileManager.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/ChatHistory/Services/ChatHistoryManager.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/ChatHistory/Services/ChatHistoryManager.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/InferenceEngine/DiffusionSession.h](apps/iOS/MNNLLMChat/MNNLLMiOS/InferenceEngine/DiffusionSession.h)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/InferenceEngine/DiffusionSession.mm](apps/iOS/MNNLLMChat/MNNLLMiOS/InferenceEngine/DiffusionSession.mm)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Views/BenchmarkSubViews/MetricCard.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Views/BenchmarkSubViews/MetricCard.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Views/BenchmarkSubViews/ModelSelectionCard.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Views/BenchmarkSubViews/ModelSelectionCard.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Views/BenchmarkSubViews/PerformanceMetricView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Views/BenchmarkSubViews/PerformanceMetricView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Views/BenchmarkSubViews/ProgressCard.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Views/BenchmarkSubViews/ProgressCard.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Views/BenchmarkSubViews/ResultsCard.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Views/BenchmarkSubViews/ResultsCard.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Views/BenchmarkSubViews/StatusCard.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Views/BenchmarkSubViews/StatusCard.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Views/BenchmarkView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Views/BenchmarkView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/CommonToolbarView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/CommonToolbarView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/LocalModelList/Views/LocalModelListView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/LocalModelList/Views/LocalModelListView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/LocalModelList/Views/LocalModelRowView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/LocalModelList/Views/LocalModelRowView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/MainTabView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/MainTabView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelInfo.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelInfo.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelListView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelListView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelRowView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelRowView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/SearchBar.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/SearchBar.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Services/Storage/ModelStorageManager.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Services/Storage/ModelStorageManager.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Services/TagTranslation/TagTranslationManager.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Services/TagTranslation/TagTranslationManager.swift)

</details>



## Purpose and Scope

This document describes the iOS application's model management and download system, which handles model discovery, downloading, persistent storage, and metadata management. The system enables users to browse available models from remote repositories, download them to local storage, and manage their installed models via a specialized local loading mechanism.

The system is designed to handle fully offline operations once models are downloaded, ensuring high privacy for multimodal conversations.

## Architecture Overview

The model management system consists of three main layers: presentation (views), business logic (view models), and persistence (storage managers). The system integrates with the Hub library for ModelScope downloads and maintains local state for model metadata.

### System Architecture Diagram

```mermaid
graph TB
    subgraph "Presentation Layer (SwiftUI)"
        MainTabView["MainTabView"]
        ModelListView["ModelListView<br/>(Model Market Tab)"]
        LocalModelListView["LocalModelListView<br/>(My Model Tab)"]
        ModelRowView["ModelRowView"]
    end
    
    subgraph "Business Logic Layer"
        ModelListViewModel["ModelListViewModel<br/>@Published models<br/>@Published downloadProgress<br/>@Published currentlyDownloading"]
        ModelInfo["ModelInfo<br/>modelName, tags, sources<br/>isDownloaded, cachedSize"]
    end
    
    subgraph "Services Layer"
        ModelClient["ModelClient<br/>getModelInfo()<br/>downloadModel()"]
        ModelStorageManager["ModelStorageManager<br/>downloadedModels<br/>lastUsedModels<br/>cachedSizes"]
        FileOperationManager["FileOperationManager<br/>calculateDirectorySize()"]
    end
    
    subgraph "External Dependencies"
        HubApi["HubApi (Hub Library)<br/>ModelScope SDK"]
        BundleResources["Bundle.main<br/>LocalModel folder"]
    end
    
    MainTabView --> ModelListViewModel
    ModelListView --> ModelListViewModel
    LocalModelListView --> ModelListViewModel
    ModelRowView --> ModelListViewModel
    
    ModelListViewModel --> ModelClient
    ModelListViewModel --> ModelStorageManager
    ModelListViewModel --> FileOperationManager
    ModelListViewModel --> ModelInfo
    
    ModelClient --> HubApi
    ModelInfo --> HubApi
    ModelInfo --> BundleResources
    
    ModelStorageManager -.persists to.-> UserDefaults[("UserDefaults")]
```

Sources: [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/MainTabView.swift:10-81](), [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift:12-30](), [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Services/Storage/ModelStorageManager.swift:10-18]()

## Model Data Structure

### ModelInfo Entity

The `ModelInfo` struct is the core data model representing an LLM or Diffusion model. It contains both static metadata (from remote API) and runtime state [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelInfo.swift:11-26]().

**Key Properties:**

| Property | Type | Purpose |
|----------|------|---------|
| `modelName` | String | Human-readable model name [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelInfo.swift:14]() |
| `tags` | [String] | Classification tags (e.g., "local", "deepThinking") [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelInfo.swift:15]() |
| `sources` | [String: String]? | Download sources by key (modelscope, huggingface, local) [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelInfo.swift:20]() |
| `isDownloaded` | Bool | Runtime: whether model exists locally [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelInfo.swift:24]() |
| `localPath` | String | Computed property resolving actual file system path [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelInfo.swift:98]() |

### Model Identity Resolution

```mermaid
graph LR
    subgraph "ModelInfo Identity Resolution"
        Sources["sources dictionary<br/>modelscope: repo/id<br/>huggingface: repo/id<br/>local: local/path"]
        ModelSourceManager["ModelSourceManager<br/>selectedSource"]
        Sources --> IdComputation["id property<br/>computed from selectedSource"]
        ModelSourceManager --> IdComputation
        IdComputation --> UniqueId["Unique model ID<br/>e.g., taobao-mnn/Qwen3-0.6B"]
    end
    
    subgraph "Path Resolution Logic"
        LocalSource["sources[local]"]
        BundleRoot["Bundle.main.resourcePath"]
        HubApi["HubApi.localRepoLocation()"]
        
        LocalSource -->|bundle_root/ prefix| BundleRoot
        LocalSource -->|local/ prefix| LocalModelFolder["LocalModel folder"]
        Sources -->|no local source| HubApi
        
        BundleRoot --> LocalPath["localPath property"]
        LocalModelFolder --> LocalPath
        HubApi --> LocalPath
    end
```

Sources: [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelInfo.swift:68-82](), [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelInfo.swift:98-128]()

## Model Discovery and Loading

The system implements a multi-stage discovery process to load models from both remote servers and local app resources.

### Local Model Loading Pipeline

The `ModelListViewModel` attempts to load models from the application bundle using three methods [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift:72-134]():

1.  **ModelIndex.json**: The primary method for discovering available local models. `ModelInfo.getAvailableLocalModels()` parses this file to populate the local model list [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift:76]().
2.  **Bundle Root (Legacy)**: Checks `Bundle.main.resourcePath` for core model files like `llm.mnn` and `config.json`. If found, it creates a `Qwen3-0.6B-MNN-Built-In` entry [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift:91-115]().
3.  **LocalModel Folder**: Scans the `LocalModel` directory for additional model folders. This is the fallback for non-flattened structures and specialized models like Sana Diffusion [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift:122-128]().

### Model Discovery Flow

```mermaid
flowchart TD
    Init["ModelListViewModel.init()"]
    Fetch["fetchModels()"]
    
    Remote["ModelClient.shared.getModelInfo()<br/>Fetch from CDN/Market"]
    Local["loadLocalModels()"]
    
    IndexJSON["ModelInfo.getAvailableLocalModels()<br/>Parse ModelIndex.json"]
    BundleScan["Scan Bundle.main.resourcePath<br/>for config.json/llm.mnn"]
    FolderScan["processLocalModelFolder()<br/>Scan /LocalModel/ subdirectory"]
    
    Merge["Merge Model Lists"]
    Sync["syncDownloadStatus()<br/>Check ModelStorageManager"]
    Sort["sortModels()<br/>Priority: Downloading > Pinned > Downloaded"]
    
    Init --> Fetch
    Fetch --> Remote
    Fetch --> Local
    
    Local --> IndexJSON
    Local --> BundleScan
    Local --> FolderScan
    
    Remote --> Merge
    IndexJSON --> Merge
    BundleScan --> Merge
    FolderScan --> Merge
    
    Merge --> Sync
    Sync --> Sort
```

Sources: [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift:52-55](), [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift:72-134](), [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift:321-361]()

## Download System

### Progress and State Management

The `ModelListViewModel` manages the download lifecycle for remote models. It enforces a single-download constraint where only one model can be downloaded at a time [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift:22-23]().

- **Currently Downloading**: Tracked via `currentlyDownloading` ID [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift:23]().
- **Progress Map**: `downloadProgress` dictionary stores `[modelId: Double]` progress values [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift:22]().

### Download Execution Sequence

```mermaid
sequenceDiagram
    participant User
    participant Row as ModelRowView
    participant VM as ModelListViewModel
    participant Client as ModelClient
    participant Store as ModelStorageManager
    
    User->>Row: Tap Download
    Row->>VM: downloadModel(model)
    VM->>VM: Set currentlyDownloading = model.id
    VM->>Client: downloadModel(model, progressHandler)
    
    loop Every Chunk
        Client-->>VM: Update Progress
        VM-->>Row: Refresh UI Progress Bar
    end
    
    Client-->>VM: Completion
    VM->>Store: markModelAsDownloaded(modelName)
    VM->>VM: Update models[index].isDownloaded = true
    VM->>VM: Clear currentlyDownloading
```

Sources: [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelRowView.swift:101-106](), [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift:388-440](), [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Services/Storage/ModelStorageManager.swift:58-64]()

## Persistent Storage and Caching

The `ModelStorageManager` singleton acts as the persistence layer, wrapping `UserDefaults` to track model states [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Services/Storage/ModelStorageManager.swift:10-18]().

### Storage Keys and Data

| Storage Key | Data Type | Description |
|-------------|-----------|-------------|
| `com.mnnllm.downloadedModels` | `[String]` | Array of model names successfully downloaded [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Services/Storage/ModelStorageManager.swift:39-46]() |
| `com.mnnllm.lastUsedModels` | `[String: Date]` | Map of model names to their last usage timestamp [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Services/Storage/ModelStorageManager.swift:20-27]() |
| `com.mnnllm.cachedSizes` | `[String: Int64]` | Cached directory sizes to avoid re-calculation [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Services/Storage/ModelStorageManager.swift:77-84]() |

### Model Selection and Navigation

When a model is selected (either from "My Model" or "Model Market"), the `MainTabView` handles the navigation to the `LLMChatView` [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/MainTabView.swift:85-102]().

1.  **Selection**: `viewModel.selectModel(model)` is called from the list view [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/LocalModelList/Views/LocalModelListView.swift:39]().
2.  **Observation**: `MainTabView` observes `modelListViewModel.selectedModel` [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/MainTabView.swift:85]().
3.  **Navigation**: If the model is downloaded, `navigateToChat` becomes `true`, pushing the `LLMChatView` onto the `NavigationStack` [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/MainTabView.swift:108-120]().

Sources: [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/MainTabView.swift:85-120](), [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/LocalModelList/Views/LocalModelListView.swift:36-43](), [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift:365-374]()

---

