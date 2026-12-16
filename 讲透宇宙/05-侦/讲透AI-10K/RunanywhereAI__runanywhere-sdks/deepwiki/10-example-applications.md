<!-- source: DeepWiki mcp.deepwiki.com · repo RunanywhereAI/runanywhere-sdks · page 10 Example Applications · fetched 2026-11-19 -->

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/android/RunAnywhereAI/app/build.gradle.kts](examples/android/RunAnywhereAI/app/build.gradle.kts)
- [examples/android/RunAnywhereAI/app/src/main/AndroidManifest.xml](examples/android/RunAnywhereAI/app/src/main/AndroidManifest.xml)
- [examples/android/RunAnywhereAI/app/src/main/java/com/runanywhere/runanywhereai/MainActivity.kt](examples/android/RunAnywhereAI/app/src/main/java/com/runanywhere/runanywhereai/MainActivity.kt)
- [examples/android/RunAnywhereAI/app/src/main/java/com/runanywhere/runanywhereai/RunAnywhereApplication.kt](examples/android/RunAnywhereAI/app/src/main/java/com/runanywhere/runanywhereai/RunAnywhereApplication.kt)
- [examples/android/RunAnywhereAI/build.gradle.kts](examples/android/RunAnywhereAI/build.gradle.kts)
- [examples/android/RunAnywhereAI/gradle.properties](examples/android/RunAnywhereAI/gradle.properties)
- [examples/android/RunAnywhereAI/gradle/libs.versions.toml](examples/android/RunAnywhereAI/gradle/libs.versions.toml)
- [examples/android/RunAnywhereAI/gradle/wrapper/gradle-wrapper.properties](examples/android/RunAnywhereAI/gradle/wrapper/gradle-wrapper.properties)
- [examples/android/RunAnywhereAI/scripts/stage-sdk-aars.sh](examples/android/RunAnywhereAI/scripts/stage-sdk-aars.sh)
- [examples/android/RunAnywhereAI/settings.gradle.kts](examples/android/RunAnywhereAI/settings.gradle.kts)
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
- [examples/ios/RunAnywhereAI/RunAnywhereAI/Helpers/AdaptiveLayout.swift](examples/ios/RunAnywhereAI/RunAnywhereAI/Helpers/AdaptiveLayout.swift)
- [run](run)
- [run.bat](run.bat)
- [sdk/runanywhere-kotlin/gradle/libs.versions.toml](sdk/runanywhere-kotlin/gradle/libs.versions.toml)
- [sdk/runanywhere-kotlin/settings.gradle.kts](sdk/runanywhere-kotlin/settings.gradle.kts)
- [sdk/runanywhere-swift/Sources/RunAnywhere/Foundation/Security/KeychainManager.swift](sdk/runanywhere-swift/Sources/RunAnywhere/Foundation/Security/KeychainManager.swift)
- [sdk/runanywhere-swift/Sources/RunAnywhere/Public/Configuration/SDKEnvironment.swift](sdk/runanywhere-swift/Sources/RunAnywhere/Public/Configuration/SDKEnvironment.swift)
- [sdk/runanywhere-swift/Sources/RunAnywhere/Public/Extensions/Storage/RunAnywhere+Storage.swift](sdk/runanywhere-swift/Sources/RunAnywhere/Public/Extensions/Storage/RunAnywhere+Storage.swift)
- [sdk/runanywhere-swift/Sources/RunAnywhere/Public/Extensions/VoiceAgent/VoiceAgentTypes.swift](sdk/runanywhere-swift/Sources/RunAnywhere/Public/Extensions/VoiceAgent/VoiceAgentTypes.swift)
- [sdk/runanywhere-swift/Sources/RunAnywhere/Public/RunAnywhere.swift](sdk/runanywhere-swift/Sources/RunAnywhere/Public/RunAnywhere.swift)

</details>



This document describes the example applications that demonstrate RunAnywhere SDK integration across various platforms. These applications serve as reference implementations for SDK features including LLM chat, speech-to-text, text-to-speech, vision language models, and integrated voice assistant capabilities.

**Scope**: This page provides a high-level overview of the example applications. For detailed information on each platform's example app, refer to their respective child pages:
- [iOS Example App](#10.1)
- [Android Example App](#10.2)
- [Web Example App](#10.3)
- [React Native Example App](#10.4)
- [Flutter Example App](#10.5)

## Overview of Example Applications

The RunAnywhere SDK provides example applications for each supported platform to showcase its capabilities and provide a starting point for developers. These applications demonstrate how to integrate the SDK for various AI modalities, including:
- **Chat**: Large Language Model (LLM) text generation, often with streaming, tool calling, and RAG capabilities.
- **Voice**: Speech-to-Text (STT), Text-to-Speech (TTS), and a full Voice Assistant pipeline with Voice Activity Detection (VAD).
- **Vision**: Vision Language Model (VLM) capabilities for multimodal input.
- **Model Management**: UI for discovering, downloading, loading, and managing on-device models.
- **Settings**: Configuration of SDK parameters, API keys, and environment settings.

Each example application is built using the native UI framework of its platform (e.g., SwiftUI for iOS, Jetpack Compose for Android, React for Web, React Native for cross-platform mobile, Flutter for cross-platform mobile). Despite using different UI technologies, they aim to provide a consistent set of features and demonstrate similar integration patterns with the underlying RunAnywhere SDK.

## Common Architectural Patterns

While each example app uses its platform's idiomatic UI framework, they share common architectural patterns for interacting with the RunAnywhere SDK. This consistency highlights the SDK's cross-platform design and ease of integration.

### Application Structure

```mermaid
graph TB
    subgraph "Application Entry Point"
        iOSApp["iOS: RunAnywhereAIApp.swift<br/>@main struct"]
        AndroidApp["Android: RunAnywhereApplication.kt<br/>Application class"]
        WebRoot["Web: index.html / main.ts<br/>Root component"]
        RNApp["React Native: App.tsx<br/>Root component"]
        FlutterApp["Flutter: main.dart<br/>Root Widget"]
    end
    
    subgraph "SDK Initialization"
        Phase1["Phase 1: Core Init<br/>RunAnywhere.initialize()"]
        Phase2["Phase 2: Services Init<br/>completeServicesInitialization()"]
        ModReg["Module Registration<br/>LlamaCPP.register()<br/>ONNX.register()"]
    end
    
    subgraph "Navigation Structure"
        TabNav["Tab Navigation"]
        Tab0["Tab 0: Chat"]
        Tab1["Tab 1: Voice"]
        Tab2["Tab 2: Vision"]
        Tab3["Tab 3: Models"]
        Tab4["Tab 4: Settings"]
    end
    
    subgraph "Feature Screens"
        ChatScreen["Chat:<br/>iOS: ChatInterfaceView<br/>Android: ChatScreen<br/>Web: ChatTab<br/>RN: ChatScreen<br/>Flutter: ChatScreen"]
        VoiceScreen["Voice:<br/>iOS: VoiceAssistantView<br/>Android: VoiceAssistantScreen<br/>Web: VoiceTab<br/>RN: VoiceAssistantScreen<br/>Flutter: VoiceAssistantScreen"]
        VisionScreen["Vision:<br/>iOS: VLMCameraView<br/>Android: VLMCameraScreen<br/>Web: VisionTab<br/>RN: VLMScreen<br/>Flutter: VisionScreen"]
        ModelsScreen["Models:<br/>iOS: SimplifiedModelsView<br/>Android: ModelSelectionBottomSheet<br/>Web: StorageTab<br/>RN: ModelSelectionSheet<br/>Flutter: ModelManagementScreen"]
        SettingsScreen["Settings:<br/>iOS: CombinedSettingsView<br/>Android: SettingsScreen<br/>Web: SettingsTab<br/>RN: SettingsScreen<br/>Flutter: SettingsScreen"]
    end
    
    iOSApp --> Phase1
    AndroidApp --> Phase1
    WebRoot --> Phase1
    RNApp --> Phase1
    FlutterApp --> Phase1
    
    Phase1 --> Phase2
    Phase2 --> ModReg
    
    ModReg --> TabNav
    
    TabNav --> Tab0
    TabNav --> Tab1
    TabNav --> Tab2
    TabNav --> Tab3
    TabNav --> Tab4
    
    Tab0 --> ChatScreen
    Tab1 --> VoiceScreen
    Tab2 --> VisionScreen
    Tab3 --> ModelsScreen
    Tab4 --> SettingsScreen
    
    ChatScreen --> "SDK APIs"
    VoiceScreen --> "SDK APIs"
    VisionScreen --> "SDK APIs"
    ModelsScreen --> "SDK APIs"
    SettingsScreen --> "SDK APIs"
```
Sources: [examples/ios/RunAnywhereAI/RunAnywhereAI/App/RunAnywhereAIApp.swift:28-87](), [examples/android/RunAnywhereAI/app/src/main/java/com/runanywhere/runanywhereai/RunAnywhereApplication.kt:31-48](), [examples/android/RunAnywhereAI/app/src/main/java/com/runanywhere/runanywhereai/MainActivity.kt](), [examples/ios/RunAnywhereAI/RunAnywhereAI/App/ContentView.swift]()

### SDK Initialization Flow

All example applications implement the two-phase initialization pattern with similar API calls, ensuring the SDK is ready before UI components interact with it.

```mermaid
sequenceDiagram
    participant App as App Entry Point
    participant SDK as RunAnywhere SDK
    participant Backend as Backend Modules
    participant Registry as Model Registry
    
    rect rgb(240, 240, 240)
        Note over App,SDK: Phase 1: Core Initialization (Synchronous)
        App->>SDK: initialize(apiKey?, baseURL?, environment)
        SDK->>SDK: Setup platform bridge (e.g., CppBridge, JNI, WASM)
        SDK->>SDK: Initialize EventBus
        SDK-->>App: Returns quickly (1-5ms)
    end
    
    rect rgb(240, 240, 240)
        Note over App,SDK: Backend Module Registration
        App->>Backend: LlamaCPP.register()
        Backend->>SDK: Registers TEXT_GENERATION capability
        App->>Backend: ONNX.register()
        Backend->>SDK: Registers STT/TTS/VAD capabilities
        App->>Backend: MLX.register() (iOS/macOS)
        Backend->>SDK: Registers TEXT_GENERATION capability
        App->>Backend: QHexRT.register() (Android)
        Backend->>SDK: Registers TEXT_GENERATION capability
    end
    
    rect rgb(240, 240, 240)
        Note over App,SDK: Phase 2: Services Initialization (Asynchronous)
        App->>SDK: completeServicesInitialization()
        SDK->>SDK: Setup HTTP transport, device registration, telemetry
        SDK->>Registry: Bootstrap model catalog (e.g., from Hugging Face)
        SDK-->>App: Signals `areServicesReady = true`
    end
    
    rect rgb(240, 240, 240)
        Note over App,Registry: Model Registration (Example-specific)
        loop For each sample model
            App->>Registry: registerModel(id, name, url, framework, modality, size)
        end
    end
    
    SDK-->>App: SDK Ready for UI Interaction
```
Sources: [examples/ios/RunAnywhereAI/RunAnywhereAI/App/RunAnywhereAIApp.swift:94-122](), [examples/android/RunAnywhereAI/app/src/main/java/com/runanywhere/runanywhereai/RunAnywhereApplication.kt:73-137](), [sdk/runanywhere-swift/Sources/RunAnywhere/Public/RunAnywhere.swift:64-76]()

## Platform-Specific Example Applications

### iOS Example App

The iOS example application, `RunAnywhereAI`, is built with SwiftUI and showcases the SDK's capabilities on Apple platforms. It includes features for chat, vision, voice, benchmarks, and settings.

For details, see [iOS Example App](#10.1).

Sources: [examples/ios/RunAnywhereAI/RunAnywhereAI/App/RunAnywhereAIApp.swift]()

### Android Example App

The Android example application, `RunAnywhereAI`, is built with Jetpack Compose and provides a parallel set of features to the iOS app, demonstrating the SDK's integration on Android devices.

For details, see [Android Example App](#10.2).

Sources: [examples/android/RunAnywhereAI/app/src/main/java/com/runanywhere/runanywhereai/RunAnywhereApplication.kt](), [examples/android/RunAnywhereAI/app/src/main/java/com/runanywhere/runanywhereai/MainActivity.kt]()

### Web Example App

The Web example application is a vanilla TypeScript application that demonstrates browser-based AI features using the Web SDK, including WASM compilation and OPFS storage.

For details, see [Web Example App](#10.3).

### React Native Example App

The React Native example application showcases cross-platform mobile AI features by bridging to the native iOS and Android SDKs using Nitro Modules.

For details, see [React Native Example App](#10.4).

### Flutter Example App

The Flutter example application demonstrates cross-platform AI features on both iOS and Android using Dart FFI to bridge to the native SDKs.

For details, see [Flutter Example App](#10.5).

---

