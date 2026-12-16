<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/MNN · extra page Android Model Management · fetched 2026-11-19 -->

# Android Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/Android/MnnLlmChat/README.md](apps/Android/MnnLlmChat/README.md)
- [apps/Android/MnnLlmChat/README_CN.md](apps/Android/MnnLlmChat/README_CN.md)
- [apps/Android/MnnLlmChat/app/build.gradle](apps/Android/MnnLlmChat/app/build.gradle)
- [apps/Android/MnnLlmChat/app/src/androidTest/java/com/alibaba/mnnllm/android/api/ApiSettingsUiAutomatorTest.kt](apps/Android/MnnLlmChat/app/src/androidTest/java/com/alibaba/mnnllm/android/api/ApiSettingsUiAutomatorTest.kt)
- [apps/Android/MnnLlmChat/app/src/androidTest/java/com/alibaba/mnnllm/android/chat/ChatAutoScrollUiAutomatorTest.kt](apps/Android/MnnLlmChat/app/src/androidTest/java/com/alibaba/mnnllm/android/chat/ChatAutoScrollUiAutomatorTest.kt)
- [apps/Android/MnnLlmChat/app/src/androidTest/java/com/alibaba/mnnllm/android/modelsettings/ModelSettingsConfigUiAutomatorTest.kt](apps/Android/MnnLlmChat/app/src/androidTest/java/com/alibaba/mnnllm/android/modelsettings/ModelSettingsConfigUiAutomatorTest.kt)
- [apps/Android/MnnLlmChat/app/src/main/AndroidManifest.xml](apps/Android/MnnLlmChat/app/src/main/AndroidManifest.xml)
- [apps/Android/MnnLlmChat/app/src/main/assets/model_market.json](apps/Android/MnnLlmChat/app/src/main/assets/model_market.json)
- [apps/Android/MnnLlmChat/app/src/main/cpp/CMakeLists.txt](apps/Android/MnnLlmChat/app/src/main/cpp/CMakeLists.txt)
- [apps/Android/MnnLlmChat/app/src/main/cpp/llm_session.cpp](apps/Android/MnnLlmChat/app/src/main/cpp/llm_session.cpp)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/MnnLlmApplication.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/MnnLlmApplication.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatActivity.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatActivity.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/chatlist/ChatListComponent.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/chatlist/ChatListComponent.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/llm/LlmSession.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/llm/LlmSession.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/main/FilterComponent.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/main/FilterComponent.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/mainsettings/MainSettings.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/mainsettings/MainSettings.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/mainsettings/MainSettingsFragment.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/mainsettings/MainSettingsFragment.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/model/ModelUtils.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/model/ModelUtils.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/model/ModelVendors.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/model/ModelVendors.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelItemHolder.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelItemHolder.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelListAdapter.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelListAdapter.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelListFragment.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelListFragment.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelListItemUiState.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelListItemUiState.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelListManager.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelListManager.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelmarket/ModelMarketViewModel.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelmarket/ModelMarketViewModel.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelsettings/ModelConfig.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelsettings/ModelConfig.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelsettings/SettingsBottomSheetFragment.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelsettings/SettingsBottomSheetFragment.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/update/UpdateChecker.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/update/UpdateChecker.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/utils/FileUtils.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/utils/FileUtils.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/manager/ApiServiceActionReceiver.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/manager/ApiServiceActionReceiver.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/network/application/Routing.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/network/application/Routing.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/network/models/OpenAiChatResponseModels.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/network/models/OpenAiChatResponseModels.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/network/routes/ChatRoutes.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/network/routes/ChatRoutes.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/network/routes/ModelsRoutes.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/network/routes/ModelsRoutes.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/network/utils/MessageTransformer.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/network/utils/MessageTransformer.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/runtime/DefaultLlmRuntimeController.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/runtime/DefaultLlmRuntimeController.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/runtime/RuntimeSessionReusePolicy.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/runtime/RuntimeSessionReusePolicy.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/service/ApiRuntimeSessionStartPolicy.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/service/ApiRuntimeSessionStartPolicy.kt)
- [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/service/ApiServiceCoordinator.kt](apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/api/openai/service/ApiServiceCoordinator.kt)
- [apps/Android/MnnLlmChat/app/src/main/res/layout/fragment_settings_sheet.xml](apps/Android/MnnLlmChat/app/src/main/res/layout/fragment_settings_sheet.xml)
- [apps/Android/MnnLlmChat/app/src/main/res/values/arrays.xml](apps/Android/MnnLlmChat/app/src/main/res/values/arrays.xml)
- [apps/Android/MnnLlmChat/app/src/main/res/values/strings.xml](apps/Android/MnnLlmChat/app/src/main/res/values/strings.xml)
- [apps/Android/MnnLlmChat/app/src/main/res/xml/main_settings_prefs.xml](apps/Android/MnnLlmChat/app/src/main/res/xml/main_settings_prefs.xml)
- [apps/Android/MnnLlmChat/app/src/test/java/com/alibaba/mnnllm/android/modelist/ModelListFragmentBottomPaddingTest.kt](apps/Android/MnnLlmChat/app/src/test/java/com/alibaba/mnnllm/android/modelist/ModelListFragmentBottomPaddingTest.kt)
- [apps/Android/MnnLlmChat/app/src/test/java/com/alibaba/mnnllm/api/openai/network/utils/MessageTransformerTest.kt](apps/Android/MnnLlmChat/app/src/test/java/com/alibaba/mnnllm/api/openai/network/utils/MessageTransformerTest.kt)
- [apps/Android/MnnLlmChat/app/src/test/java/com/alibaba/mnnllm/api/openai/runtime/RuntimeSessionReusePolicyTest.kt](apps/Android/MnnLlmChat/app/src/test/java/com/alibaba/mnnllm/api/openai/runtime/RuntimeSessionReusePolicyTest.kt)
- [apps/Android/MnnLlmChat/app/src/test/java/com/alibaba/mnnllm/api/openai/service/ApiRuntimeSessionStartPolicyTest.kt](apps/Android/MnnLlmChat/app/src/test/java/com/alibaba/mnnllm/api/openai/service/ApiRuntimeSessionStartPolicyTest.kt)
- [apps/Android/MnnLlmChat/scripts/release.sh](apps/Android/MnnLlmChat/scripts/release.sh)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/op/PromptCacheTest.cpp](test/op/PromptCacheTest.cpp)
- [transformers/llm/engine/app/mls.cpp](transformers/llm/engine/app/mls.cpp)
- [transformers/llm/engine/app/mls_server.cpp](transformers/llm/engine/app/mls_server.cpp)
- [transformers/llm/engine/app/mls_server.hpp](transformers/llm/engine/app/mls_server.hpp)
- [transformers/llm/engine/app/remote_model_downloader.cpp](transformers/llm/engine/app/remote_model_downloader.cpp)

</details>



This document describes the model management subsystem in the Android MNN LLM Chat application. This system handles fetching model metadata via a centralized JSON market, orchestrating multi-source downloads, managing local storage organization, and handling persistent model configurations.

---

## Model Market and Metadata

The application uses a centralized JSON-based model market to discover and categorize available LLM, Diffusion, and Multimodal models.

### Market JSON Format
The market metadata is defined in `model_market.json`. It includes versioning, vendor ordering, and a comprehensive list of models with their respective sources and hardware requirements.

**Key Structure Fields**:
- `version`: String version used to trigger updates [apps/Android/MnnLlmChat/app/src/main/assets/model_market.json:2]().
- `tagTranslations`: Localization mapping for tags like "Vision", "Think", "ImageGen" [apps/Android/MnnLlmChat/app/src/main/assets/model_market.json:3-13]().
- `quickFilterTags`: Defines the UI filter chips (e.g., NPU, Video, Audio) [apps/Android/MnnLlmChat/app/src/main/assets/model_market.json:14-23]().
- `models`: An array of model objects containing metadata [apps/Android/MnnLlmChat/app/src/main/assets/model_market.json:46]().
  - `modelName`: Unique identifier for the model [apps/Android/MnnLlmChat/app/src/main/assets/model_market.json:48]().
  - `sources`: Mapping of providers (HuggingFace, ModelScope) to repository paths [apps/Android/MnnLlmChat/app/src/main/assets/model_market.json:57-60]().
  - `min_app_version`: Minimum app version required to run the model [apps/Android/MnnLlmChat/app/src/main/assets/model_market.json:61]().
  - `file_size`: Total size in bytes for download progress calculation [apps/Android/MnnLlmChat/app/src/main/assets/model_market.json:64]().

### Repository Management Flow
The `ModelRepository` manages the lifecycle of this metadata. The application supports "hot updates" where a remote model list can be fetched to display new models without requiring a full APK update [apps/Android/MnnLlmChat/README_CN.md:182]().

Sources: [apps/Android/MnnLlmChat/app/src/main/assets/model_market.json:1-120](), [apps/Android/MnnLlmChat/README_CN.md:182-183]()

---

## Download Manager and Distribution

MNN Android uses a robust download system designed to handle multi-gigabyte model files over unstable mobile networks.

### Distribution Sources
The app supports three primary distribution channels, configurable in `MainSettingsFragment` [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/mainsettings/MainSettingsFragment.kt:99-139]():
1. **HuggingFace**: Global distribution via `taobao-mnn` organization [apps/Android/MnnLlmChat/app/src/main/assets/model_market.json:58]().
2. **ModelScope**: Optimized for users in mainland China via the `MNN` organization [apps/Android/MnnLlmChat/app/src/main/assets/model_market.json:59]().
3. **Modelers**: An alternative source for specific model types [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/mainsettings/MainSettingsFragment.kt:105]().
4. **Local/ADB**: Support for side-loading models via `adb push` to the device storage [apps/Android/MnnLlmChat/README_CN.md:208]().

### Download Architecture
The system utilizes a foreground service to ensure downloads are not interrupted by the Android system's memory management or background limitations.

```mermaid
graph TB
    subgraph "UI Space (Kotlin)"
        MIF["ModelListFragment"] -- "starts" --> MIC["ModelItemHolder"]
        MIC -- "triggers" --> MDM["ModelDownloadManager"]
    end

    subgraph "Service Space (Android)"
        MDM -- "binds" --> DFS["DownloadForegroundService"]
        DFS -- "manages" --> ADM["Android DownloadManager"]
    end

    subgraph "Storage Space"
        ADM -- "writes to" --> LSO["Local Storage Organization"]
        LSO -- "notifies" --> DP["DownloadPersistentData"]
    end

    DP -- "updates" --> MIC
    
    style DFS stroke-dasharray: 5 5
```

**Key Entities**:
- `ModelDownloadManager`: Singleton that provides an API for checking download status and starting/pausing tasks [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelItemHolder.kt:47]().
- `DownloadInfo`: Data class containing `DownloadState` (DOWNLOADING, PAUSED, COMPLETED, FAILED) and byte-level progress [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelItemHolder.kt:15-16]().
- `DownloadForegroundService`: Handles the `FOREGROUND_SERVICE_DATA_SYNC` type to maintain network activity [apps/Android/MnnLlmChat/app/src/main/AndroidManifest.xml:57-58]().

Sources: [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelItemHolder.kt:47-48](), [apps/Android/MnnLlmChat/app/src/main/AndroidManifest.xml:56-58](), [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/mainsettings/MainSettingsFragment.kt:99-139]()

---

## Local Storage and Organization

Once downloaded, models are organized in a specific directory structure to facilitate the engine's loading process.

### Directory Structure
Models are typically stored in the app's files directory. The system includes a `StorageManagementActivity` to help users manage the significant disk space required by LLMs [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/mainsettings/MainSettingsFragment.kt:148-152]().

```text
/data/user/0/com.alibaba.mnnllm.android/files/
└── models/
    └── qwen-7b-mnn/
        ├── config.json          # Model runtime configuration
        ├── extra_config.json    # User-specific overrides (threads, precision)
        ├── model.mnn            # MNN Computation Graph
        ├── model.mnn.weight     # Quantized weights
        └── tokenizer.txt        # Vocabulary for text processing
```

### Configuration and Session Management
The application uses a configuration system that distinguishes between the base model settings and user-defined runtime parameters.

- **Config Merging**: The `LlmSession` constructor in C++ takes `config` and `extra_config` JSON objects [apps/Android/MnnLlmChat/app/src/main/cpp/llm_session.cpp:177-178]().
- **Mmap Support**: To reduce memory pressure, the app supports memory-mapping weights via `use_mmap` settings [apps/Android/MnnLlmChat/app/src/main/res/values/strings.xml:96]().
- **Cleanup**: `ModelDeletionHelper` is used to remove model files and clear associated `mmap` caches when a user deletes a model [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelItemHolder.kt:150-165]().

Sources: [apps/Android/MnnLlmChat/app/src/main/cpp/llm_session.cpp:170-185](), [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelItemHolder.kt:150-165](), [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/mainsettings/MainSettingsFragment.kt:148-152]()

---

## Code Entity Association

The following diagram bridges the high-level management concepts to specific classes and files in the repository.

```mermaid
classDiagram
    class ModelItemHolder {
        +bind(ModelItemWrapper)
        +updateProgress(DownloadInfo)
        -render(ModelListItemUiState)
    }
    class ModelDownloadManager {
        <<Singleton>>
        +getInstance(Context)
        +startDownload(ModelItem)
        +getDownloadInfo(String modelId)
    }
    class MainSettingsFragment {
        +setupDownloadProvider()
        +setupStorageManagement()
    }
    class LlmSession {
        +LlmSession(String path, Json config)
        +Reset()
    }

    ModelItemHolder ..> ModelDownloadManager : uses to check status
    ModelDownloadManager ..> DownloadForegroundService : orchestrates
    MainSettingsFragment ..> ModelRepository : clears on provider change
    LlmSession ..> LlmNative : JNI Call
    
    %% File associations
    ModelItemHolder -- "ModelItemHolder.kt"
    ModelDownloadManager -- "ModelDownloadManager.java"
    MainSettingsFragment -- "MainSettingsFragment.kt"
    LlmSession -- "llm_session.cpp"
```

**Key Interactions**:
1. **Provider Switching**: When the download provider is changed (e.g., from HuggingFace to ModelScope), `ModelRepository.clear()` is called to force a metadata refresh [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/mainsettings/MainSettingsFragment.kt:134]().
2. **UI Updates**: `ModelItemHolder` renders the UI state (title, tags, status) based on the `ModelListItemUiStateFactory` [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelItemHolder.kt:78-84]().
3. **Session Loading**: `ChatActivity` initiates the model loading sequence via `setupSession()` [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatActivity.kt:140]().

Sources: [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/modelist/ModelItemHolder.kt:71-107](), [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/mainsettings/MainSettingsFragment.kt:122-137](), [apps/Android/MnnLlmChat/app/src/main/java/com/alibaba/mnnllm/android/chat/ChatActivity.kt:111-142]()

---

