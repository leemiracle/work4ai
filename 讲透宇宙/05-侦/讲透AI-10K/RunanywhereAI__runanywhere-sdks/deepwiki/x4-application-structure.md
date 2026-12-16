<!-- source: DeepWiki mcp.deepwiki.com · repo RunanywhereAI/runanywhere-sdks · extra page Application Structure · fetched 2026-11-19 -->

# Application Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ios/RunAnywhereAI/RunAnywhereAI/App/ContentView.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/App/ContentView.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/App/RunAnywhereAIApp.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/App/RunAnywhereAIApp.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Core/Services/ConversationStore.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Core/Services/ConversationStore.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/Models/ChatNotificationNames.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/Models/ChatNotificationNames.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel+Documents.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel+Documents.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel+Events.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel+Events.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel+ModelManagement.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel+ModelManagement.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel+Vision.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel+Vision.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/Views/ChatDetailsView.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/Views/ChatDetailsView.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/Views/ChatInterfaceView.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/Views/ChatInterfaceView.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/ModelListViewModel.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/ModelListViewModel.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/ModelSelectionRows.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/ModelSelectionRows.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/ModelSelectionSheet.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/ModelSelectionSheet.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/ModelStatusComponents.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/ModelStatusComponents.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/SimplifiedModelsView.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/SimplifiedModelsView.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Settings/CombinedSettingsView.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Settings/CombinedSettingsView.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Settings/ToolSettingsView.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Settings/ToolSettingsView.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Storage/StorageView.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Storage/StorageView.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Storage/StorageViewModel.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Storage/StorageViewModel.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/SpeechToTextView.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/SpeechToTextView.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/TextToSpeechView.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/TextToSpeechView.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAgentViewModel.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAgentViewModel.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAssistantView.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAssistantView.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/VoiceKeyboard/FlowSessionManager.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/VoiceKeyboard/FlowSessionManager.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/VoiceKeyboard/VoiceDictationManagementView.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/VoiceKeyboard/VoiceDictationManagementView.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/VoiceKeyboard/VoiceDictationManagementViewModel.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Features/VoiceKeyboard/VoiceDictationManagementViewModel.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Helpers/AdaptiveLayout.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Helpers/AdaptiveLayout.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Info.plist](examples/ios/RunAnywhereAI/RunAnywhereAI/Info.plist)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Shared/SharedConstants.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Shared/SharedConstants.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Shared/SharedDataBridge.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Shared/SharedDataBridge.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereKeyboard/KeyboardViewController.swift](examples/ios/RunAnywhereAI/RunAnywhereKeyboard/KeyboardViewController.swift)
- [sdk/runanywhere-swift/Sources/RunAnywhere/Features/STT/Services/AudioCaptureManager.swift](sdk/runanywhere-swift/Sources/RunAnywhere/Features/STT/Services/AudioCaptureManager.swift)
- [sdk/runanywhere-swift/Sources/RunAnywhere/Foundation/Security/KeychainManager.swift](sdk/runanywhere-swift/Sources/RunAnywhere/Foundation/Security/KeychainManager.swift)
- [sdk/runanywhere-swift/Sources/RunAnywhere/Public/Configuration/SDKEnvironment.swift](sdk/runanywhere-swift/Sources/RunAnywhere/Public/Configuration/SDKEnvironment.swift)
- [sdk/runanywhere-swift/Sources/RunAnywhere/Public/Extensions/Storage/RunAnywhere+Storage.swift](sdk/runanywhere-swift/Sources/RunAnywhere/Public/Extensions/Storage/RunAnywhere+Storage.swift)
- [sdk/runanywhere-swift/Sources/RunAnywhere/Public/Extensions/VoiceAgent/VoiceAgentTypes.swift](sdk/runanywhere-swift/Sources/RunAnywhere/Public/Extensions/VoiceAgent/VoiceAgentTypes.swift)
- [sdk/runanywhere-swift/Sources/RunAnywhere/Public/RunAnywhere.swift](sdk/runanywhere-swift/Sources/RunAnywhere/Public/RunAnywhere.swift)

</details>



## Purpose and Scope

This document describes the architecture and organization of the iOS example application located in [examples/ios/RunAnywhereAI](). The example app demonstrates the RunAnywhere SDK's capabilities across several feature areas: chat (LLM), vision, voice assistant, speech-to-text, text-to-speech, model management, and settings. It also details the architecture of the associated Voice Keyboard and Activity Extension.

For details about the Swift SDK packages themselves, see [Core Architecture](#4.1). For SDK initialization and usage patterns, see [Initialization and Configuration](#4.2).

---

## Application Entry Point

The application begins at `RunAnywhereAIApp.swift` [examples/ios/RunAnywhereAI/RunAnywhereAI/App/RunAnywhereAIApp.swift:28-80](), which implements a two-phase initialization pattern for the SDK.

### Initialization Flow

The `RunAnywhereAIApp` struct, conforming to `App`, manages the SDK's lifecycle. It uses `@State` and `@StateObject` to observe SDK initialization status and handle deep links.

```mermaid
graph TD
    A[RunAnywhereAIApp @main] --> B{isSDKInitialized?}
    B -- Yes --> C[ContentView]
    B -- No, Error --> D[InitializationErrorView]
    B -- No, Loading --> E[InitializationLoadingView]

    C --> F[Deep Link Handling (startFlow)]
    F --> G[FlowActivationView]

    A --> H[Task: initializeSDK()]
    H --> I[Register Backends (LlamaCPP, MLX, ONNX)]
    I --> J[runSDKInitialize()]
    J --> K{Credentials?}
    K -- Stored/Bundled --> L[RunAnywhere.initialize(apiKey, baseURL, environment)]
    K -- Debug Default --> M[RunAnywhere.initialize()]
    K -- Release No Creds --> N[fatalError]
    L --> O[HybridDeviceState.setProvider(AppleDeviceStateProvider)]
    M --> O
    O --> P[RunAnywhere.setHfToken()]
    P --> Q[ModelCatalogBootstrap.registerAll()]
    Q --> R[refreshSDKCatalogs()]
    R --> S[isSDKInitialized = true]

    A --> T[onChange(of: scenePhase)]
    T -- .active --> H

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:2px
    style D fill:#fcc,stroke:#333,stroke-width:2px
    style E fill:#ffc,stroke:#333,stroke-width:2px
```
**Diagram: SDK Initialization Flow**

Sources:
- [examples/ios/RunAnywhereAI/RunAnywhereAI/App/RunAnywhereAIApp.swift:28-80]()
- [examples/ios/RunAnywhereAI/RunAnywhereAI/App/RunAnywhereAIApp.swift:89-122]()
- [examples/ios/RunAnywhereAI/RunAnywhereAI/App/RunAnywhereAIApp.swift:126-142]()

### SDK Initialization Configuration

The `initializeSDK()` method [examples/ios/RunAnywhereAI/RunAnywhereAI/App/RunAnywhereAIApp.swift:89-122]() orchestrates the SDK setup:
1.  **Backend Registration**: Registers available inference backends like `LlamaCPP`, `MLX`, and `ONNX` with the C++ registry [examples/ios/RunAnywhereAI/RunAnywhereAI/App/RunAnywhereAIApp.swift:94-99](). This is crucial to ensure the SDK can find providers for model requests.
2.  **Credentials Loading**: `runSDKInitialize()` [examples/ios/RunAnywhereAI/RunAnywhereAI/App/RunAnywhereAIApp.swift:126-142]() attempts to load API credentials from stored settings, bundled `RunAnywhereLocalSecrets.plist`, or `Info.plist` [examples/ios/RunAnywhereAI/RunAnywhereAI/App/RunAnywhereAIApp.swift:145-189](). In release builds, missing credentials result in a `fatalError`.
3.  **Device State Provider**: Sets up `AppleDeviceStateProvider` for platform-specific device information [examples/ios/RunAnywhereAI/RunAnywhereAI/App/RunAnywhereAIApp.swift:106]().
4.  **Hugging Face Token**: Applies a stored Hugging Face token if available [examples/ios/RunAnywhereAI/RunAnywhereAI/App/RunAnywhereAIApp.swift:107-109]().
5.  **Model Catalog Bootstrap**: Registers all default models via `ModelCatalogBootstrap.registerAll()` [examples/ios/RunAnywhereAI/RunAnywhereAI/App/RunAnywhereAIApp.swift:111]().
6.  **Refresh Catalogs**: Calls `refreshSDKCatalogs()` to ensure the SDK's model registry is up-to-date [examples/ios/RunAnywhereAI/RunAnywhereAI/App/RunAnywhereAIApp.swift:112]().

The `RunAnywhere` SDK itself handles a two-phase initialization, where Phase 1 (core setup) is synchronous and Phase 2 (services setup, like authentication and model discovery) is asynchronous [sdk/runanywhere-swift/Sources/RunAnywhere/Public/RunAnywhere.swift:6-10](). The `RunAnywhereAIApp` manages the Swift-side orchestration of this process.

Sources:
- [examples/ios/RunAnywhereAI/RunAnywhereAI/App/RunAnywhereAIApp.swift:89-122]()
- [examples/ios/RunAnywhereAI/RunAnywhereAI/App/RunAnywhereAIApp.swift:126-142]()
- [examples/ios/RunAnywhereAI/RunAnywhereAI/App/RunAnywhereAIApp.swift:145-189]()
- [sdk/runanywhere-swift/Sources/RunAnywhere/Public/RunAnywhere.swift:6-10]()

---

## Main Application Structure: `ContentView`

The `ContentView` [examples/ios/RunAnywhereAI/RunAnywhereAI/App/ContentView.swift:14-100]() is the root view of the application once the SDK is initialized. It uses a `TabView` for primary navigation, providing access to different feature areas.

```mermaid
graph TD
    A[ContentView] --> B[TabView]
    B --> C[ChatView]
    B --> D[VoiceAssistantView]
    B --> E[VisionView]
    B --> F[ModelsView]
    B --> G[SettingsView]

    subgraph "Chat Tab"
        C --> C1[ChatInterfaceView]
    end

    subgraph "Voice Tab"
        D --> D1[VoiceAssistantView]
    end

    subgraph "Vision Tab"
        E --> E1[VLMCameraView]
    end

    subgraph "Models Tab"
        F --> F1[SimplifiedModelsView]
    end

    subgraph "Settings Tab"
        G --> G1[CombinedSettingsView]
    end
```
**Diagram: `ContentView` Tab Navigation**

Each tab corresponds to a major feature of the SDK:
-   **Chat**: `ChatInterfaceView` [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/Views/ChatInterfaceView.swift:37]() for LLM interactions.
-   **Voice**: `VoiceAssistantView` [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAssistantView.swift:7]() for the full voice pipeline (STT, LLM, TTS).
-   **Vision**: `VLMCameraView` for Vision Language Model capabilities.
-   **Models**: `SimplifiedModelsView` [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/SimplifiedModelsView.swift:15]() for model management (download, load, delete).
-   **Settings**: `CombinedSettingsView` [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Settings/CombinedSettingsView.swift:14]() for SDK configuration and diagnostics.

Sources:
- [examples/ios/RunAnywhereAI/RunAnywhereAI/App/ContentView.swift:14-100]()
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/Views/ChatInterfaceView.swift:37]()
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAssistantView.swift:7]()
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/SimplifiedModelsView.swift:15]()
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Settings/CombinedSettingsView.swift:14]()

---

## ViewModels and Data Flow

The application adheres to the MVVM (Model-View-ViewModel) pattern, with SwiftUI Views observing `ObservableObject` or `@Observable` ViewModels.

```mermaid
graph TD
    A[SwiftUI View] --> B[ViewModel (ObservableObject/@Observable)]
    B --> C[RunAnywhere SDK]
    C --> D[C++ Core (RACommons)]
    D --> E[ML Backends (LlamaCPP, ONNX, MLX)]
    B --> F[Local Data Stores (e.g., ConversationStore)]
    B --> G[Shared Services (e.g., DeviceInfoService)]

    A -- "User Actions" --> B
    B -- "Update State" --> A
    B -- "Call SDK APIs" --> C
    C -- "Process Request" --> D
    D -- "Execute Inference" --> E
    E -- "Return Results" --> D
    D -- "Return Results" --> C
    C -- "Return Results" --> B
    B -- "Persist/Retrieve Data" --> F
    B -- "Access Device Info" --> G
```
**Diagram: MVVM Data Flow**

Key ViewModels include:
-   `LLMViewModel` [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel.swift:20](): Manages chat state, LLM inference, and conversation persistence. It interacts with `ConversationStore` [examples/ios/RunAnywhereAI/RunAnywhereAI/Core/Services/ConversationStore.swift:14]() for message storage.
-   `VoiceAgentViewModel` [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAgentViewModel.swift:33](): Orchestrates the STT → LLM → TTS pipeline for the voice assistant. It subscribes to `RAVoiceEvent`s from the SDK.
-   `ModelListViewModel` [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/ModelListViewModel.swift:14](): Manages the list of available and loaded models, interacting directly with `RunAnywhere.listModels()` and `RunAnywhere.downloadModel()` [sdk/runanywhere-swift/Sources/RunAnywhere/Public/Extensions/Storage/RunAnywhere+Storage.swift:183]().
-   `StorageViewModel` [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Storage/StorageViewModel.swift:13](): Provides information about disk usage and model storage.
-   `SettingsViewModel` [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Settings/CombinedSettingsView.swift:20](): Handles SDK configuration settings, including API keys and environment.

Sources:
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/ViewModels/LLMViewModel.swift:20]()
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Core/Services/ConversationStore.swift:14]()
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Voice/VoiceAgentViewModel.swift:33]()
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/ModelListViewModel.swift:14]()
- [sdk/runanywhere-swift/Sources/RunAnywhere/Public/Extensions/Storage/RunAnywhere+Storage.swift:183]()
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Storage/StorageViewModel.swift:13]()
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Settings/CombinedSettingsView.swift:20]()

---

## Shared Components

The app utilizes several reusable SwiftUI components to maintain a consistent UI and reduce code duplication.

### `ModelSelectionSheet`

The `ModelSelectionSheet` [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/ModelSelectionSheet.swift:88]() is a modal view used across various features (Chat, Voice, Vision) to allow users to select models.

```mermaid
graph TD
    A[ModelSelectionSheet] --> B{ModelSelectionContext}
    B -- .llm --> C[LLM Models]
    B -- .stt --> D[STT Models]
    B -- .tts --> E[TTS Models]
    B -- .vlm --> F[VLM Models]
    B -- .ragEmbedding --> G[RAG Embedding Models]
    B -- .ragLLM --> H[RAG LLM Models]

    A --> I[ModelListViewModel.shared]
    A --> J[DeviceInfoService.shared]
    A --> K[ModelRecommendationEngine]
    A --> L[HardwareTierResolver]

    I -- "availableModels" --> A
    J -- "deviceInfo" --> A
    K -- "recommend(tier, ...)" --> A
    L -- "resolve(from: deviceInfo)" --> A

    A -- "onModelSelected(model)" --> M[Calling ViewModel]
```
**Diagram: `ModelSelectionSheet` Architecture**

-   **Context-aware Filtering**: The `ModelSelectionContext` enum [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/ModelSelectionSheet.swift:17-86]() filters models based on the current use case (e.g., only LLM models for chat, only STT models for speech recognition).
-   **Hardware Recommendations**: It leverages `ModelRecommendationEngine` and `HardwareTierResolver` to suggest optimal models for the device's capabilities [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/ModelSelectionSheet.swift:109-110]().
-   **Download/Load Actions**: Provides UI for downloading and loading models, interacting with `ModelListViewModel` [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/ModelListViewModel.swift:168-186]().
-   **Loading Overlay**: Displays a `LoadingModelOverlay` [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/ModelSelectionRows.swift:14-44]() during model loading.

Sources:
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/ModelSelectionSheet.swift:88]()
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/ModelSelectionSheet.swift:17-86]()
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/ModelSelectionSheet.swift:109-110]()
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/ModelListViewModel.swift:168-186]()
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/ModelSelectionRows.swift:14-44]()

### `ModelStatusBanner`

While not explicitly named `ModelStatusBanner` in the iOS example, the concept of displaying loaded model status is integrated into various views, such as `ChatInterfaceView` [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/Views/ChatInterfaceView.swift:80-81]() and `SimplifiedModelsView` [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/SimplifiedModelsView.swift:175-190](). These components show the currently active model and its loading state.

Sources:
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Chat/Views/ChatInterfaceView.swift:80-81]()
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/Models/SimplifiedModelsView.swift:175-190]()

---

## Voice Keyboard and Activity Extension Architecture

The iOS example app includes a custom keyboard extension (`RunAnywhereKeyboard`) and a Live Activity extension (`RunAnywhereActivity`).

### Voice Keyboard Extension

The `RunAnywhereKeyboard` extension provides on-device voice dictation capabilities directly within any app that supports custom keyboards.

```mermaid
graph TD
    A[Host App] --> B[RunAnywhereKeyboard Extension]
    B --> C[KeyboardViewController]
    C --> D[VoiceDictationManagementViewModel]
    D --> E[RunAnywhere SDK]
    E --> F[AudioCaptureManager]
    E --> G[STT Backend (ONNX)]

    C -- "User Input" --> D
    D -- "Start/Stop Dictation" --> E
    E -- "Audio Stream" --> F
    F -- "Processed Audio" --> G
    G -- "Transcription" --> E
    E -- "Transcription Result" --> D
    D -- "Update Text" --> C
    C -- "Insert Text" --> B
    B -- "Insert Text" --> A
```
**Diagram: Voice Keyboard Extension Flow**

-   **`KeyboardViewController`**: The main entry point for the keyboard extension [examples/ios/RunAnywhereAI/RunAnywhereKeyboard/KeyboardViewController.swift:20](). It manages the keyboard UI and interacts with `VoiceDictationManagementViewModel`.
-   **`VoiceDictationManagementViewModel`**: Handles the logic for starting/stopping dictation, managing audio capture, and interacting with the `RunAnywhere` SDK for STT [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/VoiceKeyboard/VoiceDictationManagementViewModel.swift:30]().
-   **`AudioCaptureManager`**: A shared utility within the SDK for capturing audio from the microphone [sdk/runanywhere-swift/Sources/RunAnywhere/Features/STT/Services/AudioCaptureManager.swift:45]().
-   **`SharedDataBridge`**: Facilitates communication between the main app and the keyboard extension, primarily for sharing SDK initialization status and model information [examples/ios/RunAnywhereAI/RunAnywhereAI/Shared/SharedDataBridge.swift:14]().
-   **`FlowSessionManager`**: Manages the "flow" state for deep linking into the main app from the keyboard extension, allowing for more complex interactions like model selection [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/VoiceKeyboard/FlowSessionManager.swift:14]().

Sources:
- [examples/ios/RunAnywhereAI/RunAnywhereKeyboard/KeyboardViewController.swift:20]()
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/VoiceKeyboard/VoiceDictationManagementViewModel.swift:30]()
- [sdk/runanywhere-swift/Sources/RunAnywhere/Features/STT/Services/AudioCaptureManager.swift:45]()
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Shared/SharedDataBridge.swift:14]()
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Features/VoiceKeyboard/FlowSessionManager.swift:14]()

### Live Activity Extension

The Live Activity extension provides real-time feedback for ongoing dictation sessions, displaying transcription progress and audio levels on the Lock Screen or Dynamic Island.

```mermaid
graph TD
    A[VoiceDictationManagementViewModel] --> B[SharedDataBridge]
    B --> C[Live Activity Extension]
    C --> D[Live Activity UI]

    A -- "Dictation State Updates" --> B
    B -- "Publish Activity Data" --> C
    C -- "Display Real-time Info" --> D
```
**Diagram: Live Activity Extension Flow**

-   The `VoiceDictationManagementViewModel` publishes relevant dictation state (e.g., `isRecording`, `currentTranscript`, `audioLevel`) via `SharedDataBridge` [examples/ios/RunAnywhereAI/RunAnywhereAI/Shared/SharedDataBridge.swift:14]().
-   The Live Activity extension observes these updates and renders them in its UI.

Sources:
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Shared/SharedDataBridge.swift:14]()

---

