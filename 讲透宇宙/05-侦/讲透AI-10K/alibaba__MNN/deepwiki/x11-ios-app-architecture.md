<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/MNN · extra page iOS App Architecture · fetched 2026-11-19 -->

# iOS App Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [apps/iOS/MNNLLMChat/MNNLLMiOS.xcodeproj/project.pbxproj](apps/iOS/MNNLLMChat/MNNLLMiOS.xcodeproj/project.pbxproj)
- [apps/iOS/MNNLLMChat/MNNLLMiOS.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved](apps/iOS/MNNLLMChat/MNNLLMiOS.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Interactor/LLMChatInteractor.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Interactor/LLMChatInteractor.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Interactor/ThinkResultProcessor.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Interactor/ThinkResultProcessor.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Services/PerformanceMonitor.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Services/PerformanceMonitor.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Services/UIUpdateOptimizer.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Services/UIUpdateOptimizer.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/ViewModels/LLMChatViewModel.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/ViewModels/LLMChatViewModel.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Views/LLMChatView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Views/LLMChatView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/InferenceEngine/LLMInferenceEngineWrapper.h](apps/iOS/MNNLLMChat/MNNLLMiOS/InferenceEngine/LLMInferenceEngineWrapper.h)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/InferenceEngine/LLMInferenceEngineWrapper.mm](apps/iOS/MNNLLMChat/MNNLLMiOS/InferenceEngine/LLMInferenceEngineWrapper.mm)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/LocalModel/bench.txt](apps/iOS/MNNLLMChat/MNNLLMiOS/LocalModel/bench.txt)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Localizable.xcstrings](apps/iOS/MNNLLMChat/MNNLLMiOS/Localizable.xcstrings)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MNNLLMiOSApp.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MNNLLMiOSApp.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Models/TestInstance.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Models/TestInstance.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Services/BenchmarkService.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/Services/BenchmarkService.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/ViewModels/BenchmarkViewModel.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Benchmark/ViewModels/BenchmarkViewModel.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/CommonToolbarView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/CommonToolbarView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/LocalModelList/Views/LocalModelListView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/LocalModelList/Views/LocalModelListView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/LocalModelList/Views/LocalModelRowView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/LocalModelList/Views/LocalModelRowView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/MainTabView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/MainTabView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelInfo.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelInfo.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelListView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelListView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelRowSubviews/ActionButtonsView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelRowSubviews/ActionButtonsView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelRowSubviews/DownloadedButtonView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelRowSubviews/DownloadedButtonView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelRowSubviews/DownloadingButtonView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelRowSubviews/DownloadingButtonView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelRowSubviews/TagChip.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelRowSubviews/TagChip.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelRowSubviews/TagsView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelRowSubviews/TagsView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelRowView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelRowView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/SearchBar.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/SearchBar.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/SwipeActionsView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/SwipeActionsView.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Services/Source/ModelSource.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Services/Source/ModelSource.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Services/Storage/ModelStorageManager.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/Services/Storage/ModelStorageManager.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Service/Util/ModelUtils.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/Service/Util/ModelUtils.swift)
- [apps/iOS/MNNLLMChat/MNNLLMiOS/Settings/View/SettingsView.swift](apps/iOS/MNNLLMChat/MNNLLMiOS/Settings/View/SettingsView.swift)
- [source/backend/opencl/execution/buffer/SoftmaxBufExecution.cpp](source/backend/opencl/execution/buffer/SoftmaxBufExecution.cpp)

</details>



## Purpose and Scope

This document describes the architectural design of the iOS MNNLLMChat application, focusing on its SwiftUI-based structure, MVVM pattern implementation, C++ bridge layer, and navigation system. The application provides a native iOS interface for downloading, managing, and chatting with Large Language Models (LLMs) and Diffusion models powered by MNN's inference engine.

## SwiftUI Application Structure

The iOS application is built entirely using SwiftUI, Apple's declarative UI framework. The architecture follows a component-based design where views are composed of smaller, reusable components organized in a clear hierarchy.

### View Hierarchy

```mermaid
graph TB
    App["App Entry Point<br/>MNNLLMiOSApp"]
    MainTab["MainTabView<br/>Root Coordinator"]
    
    subgraph "Tab 0: My Model"
        LocalList["LocalModelListView"]
        LocalRow["LocalModelRowView"]
    end
    
    subgraph "Tab 1: Model Market"
        MarketList["ModelListView"]
        Toolbar["ToolbarView"]
        ModelRow["ModelRowView"]
    end
    
    subgraph "Tab 2: Benchmark"
        Benchmark["BenchmarkView"]
        SelectionCard["ModelSelectionCard"]
    end
    
    subgraph "Navigation Destinations"
        Chat["LLMChatView"]
        Settings["SettingsView"]
    end
    
    subgraph "Overlay Components"
        SideMenu["SideMenuView<br/>Chat History"]
        CommonToolbar["CommonToolbarView"]
    end
    
    App --> MainTab
    MainTab --> LocalList
    MainTab --> MarketList
    MainTab --> Benchmark
    MainTab --> SideMenu
    
    LocalList --> LocalRow
    LocalList --> CommonToolbar
    
    MarketList --> Toolbar
    MarketList --> ModelRow
    MarketList --> CommonToolbar
    
    MainTab -. "navigateToChat" .-> Chat
    MainTab -. "navigateToSettings" .-> Settings
```

**Sources:** [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/MainTabView.swift:34-81](), [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/MainTabView.swift:132-156](), [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/LocalModelList/Views/LocalModelListView.swift:10-57](), [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Views/ModelListView.swift:10-61]()

## MVVM Architecture Pattern

The application implements the Model-View-ViewModel (MVVM) architectural pattern to separate concerns and enable testable, maintainable code.

### MVVM Component Relationships

```mermaid
graph TB
    subgraph "Model Layer (C++ / Swift)"
        LLMInferenceEngineWrapper["LLMInferenceEngineWrapper<br/>Objective-C++ Bridge"]
        LlmCpp["MNN::Transformer::Llm<br/>C++ Engine"]
        ModelInfo["ModelInfo<br/>struct Codable"]
        ChatHistory["ChatHistory<br/>struct"]
    end
    
    subgraph "ViewModel Layer (Swift)"
        LLMChatVM["LLMChatViewModel<br/>@Published messages"]
        ModelListVM["ModelListViewModel<br/>Download orchestration"]
    end
    
    subgraph "View Layer (SwiftUI)"
        LLMChatView["LLMChatView<br/>ExyteChat integration"]
        ModelListView["ModelListView<br/>Market UI"]
    end
    
    LLMInferenceEngineWrapper --> LlmCpp
    LLMChatVM --> LLMInferenceEngineWrapper
    LLMChatVM --> DiffusionSession
    LLMChatVM --> SanaDiffusionSession
    LLMChatView --> LLMChatVM
    
    ModelListVM --> ModelClient
    ModelListView --> ModelListVM
```

**Sources:** [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/ViewModels/LLMChatViewModel.swift:14-27](), [apps/iOS/MNNLLMChat/MNNLLMiOS/InferenceEngine/LLMInferenceEngineWrapper.mm:132-181](), [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift:12-29]()

### ViewModel Implementation Details

#### LLMChatViewModel
This ViewModel manages the active chat session. It handles model initialization, streaming responses, and multimodal inputs (audio/visual).

- **Inference Engine**: Holds a reference to `LLMInferenceEngineWrapper` for text-based LLMs [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/ViewModels/LLMChatViewModel.swift:15]().
- **Diffusion Sessions**: Manages `DiffusionSession` or `SanaDiffusionSession` for image generation and style transfer models [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/ViewModels/LLMChatViewModel.swift:16-17]().
- **Streaming State**: Tracks streaming message IDs and their associated `StreamingMessageStateManager` [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/ViewModels/LLMChatViewModel.swift:24-25]().
- **Thinking Mode**: Controls the visibility and processing of `<think>` tags for models that support reasoning, such as DeepSeek [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/ViewModels/LLMChatViewModel.swift:32-33](), [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/ViewModels/LLMChatViewModel.swift:134-142]().

#### ModelListViewModel
Manages model discovery and downloading.
- **Model Discovery**: Loads models from `ModelIndex.json`, the Bundle root, and the `LocalModel` folder [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift:72-134]().
- **Download State**: Tracks progress for multiple concurrent downloads using `downloadProgress` and `currentlyDownloading` publishers [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/ModelList/Models/ModelListViewModel.swift:21-23]().

## C++ Bridge Layer

MNN is a C++ framework, so the iOS app uses an Objective-C++ bridge to communicate between the Swift UI layer and the C++ runtime.

### LLMInferenceEngineWrapper
The `LLMInferenceEngineWrapper` acts as the primary interface for LLM operations.

- **Initialization**: Creates a `MNN::Transformer::Llm` instance using `Llm::createLLM(config_path)` [apps/iOS/MNNLLMChat/MNNLLMiOS/InferenceEngine/LLMInferenceEngineWrapper.mm:143]().
- **Response Handling**: Implements a `response` method that accepts inputs (text, history, or multimodal) and streams output to a `std::ostream` or via a callback [apps/iOS/MNNLLMChat/MNNLLMiOS/InferenceEngine/LLMInferenceEngineWrapper.mm:146-150]().
- **Multimodal Support**: Maps Swift-provided media to `MultimodalPrompt` structures containing `PromptImagePart` and `PromptAudioPart` [apps/iOS/MNNLLMChat/MNNLLMiOS/InferenceEngine/LLMInferenceEngineWrapper.mm:164-177]().

### Data Flow: Swift to C++

```mermaid
sequenceDiagram
    participant V as LLMChatView (SwiftUI)
    participant VM as LLMChatViewModel (Swift)
    participant W as LLMInferenceEngineWrapper (Obj-C++)
    participant C as MNN::Transformer::Llm (C++)
    
    V->>VM: sendToLLM(draft)
    VM->>W: processInput:withOutput:
    W->>C: response(input_str, &stream)
    C-->>W: Chunk generated
    W-->>VM: Output callback(string)
    VM->>V: Update @Published messages
```

**Sources:** [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/ViewModels/LLMChatViewModel.swift:144-199](), [apps/iOS/MNNLLMChat/MNNLLMiOS/InferenceEngine/LLMInferenceEngineWrapper.mm:141-162]()

## Navigation and Flow

The application utilizes a `MainTabView` as the root container, with each tab maintaining its own `NavigationStack`.

### Navigation Flow Logic
1. **Model Discovery**: Users find models in the "Model Market" or "My Model" tabs.
2. **Selection**: Tapping a model row updates the `selectedModel` state in the `ModelListViewModel` [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/MainTabView.swift:85-89]().
3. **Transition**: the `MainTabView` triggers a `navigationDestination` to `LLMChatView` when `navigateToChat` is true [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/MainTabView.swift:143-148]().
4. **Chat Session**: The `LLMChatView` initializes the `LLMChatViewModel`, which in turn triggers the loading of the MNN model via `setupLLM(modelPath:)` [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/ViewModels/LLMChatViewModel.swift:144-199]().

### Chat Interactor
The `LLMChatInteractor` bridges the UI's `ExyteChat` message types with the application's internal data structures.
- **Message Processing**: Uses `ThinkResultProcessor` to parse `<think>` tags during streaming [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Interactor/LLMChatInteractor.swift:24](), [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Interactor/LLMChatInteractor.swift:112-123]().
- **History Integration**: Generates initial greeting and history messages via `LLMChatData` [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Interactor/LLMChatInteractor.swift:182-186]().

**Sources:** [apps/iOS/MNNLLMChat/MNNLLMiOS/MainTab/MainTabView.swift:107-120](), [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Interactor/LLMChatInteractor.swift:18-51](), [apps/iOS/MNNLLMChat/MNNLLMiOS/Chat/Interactor/LLMChatInteractor.swift:112-128]()

---

