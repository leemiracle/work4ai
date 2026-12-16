<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/LeapSDK-Examples · page 9 Glossary · fetched 2026-11-26 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [Android/LeapAudioDemo/.gitignore](Android/LeapAudioDemo/.gitignore)
- [Android/LeapAudioDemo/README.md](Android/LeapAudioDemo/README.md)
- [Android/LeapAudioDemo/app/build.gradle.kts](Android/LeapAudioDemo/app/build.gradle.kts)
- [Android/LeapAudioDemo/app/proguard-rules.pro](Android/LeapAudioDemo/app/proguard-rules.pro)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoScreen.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoScreen.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/MainActivity.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/MainActivity.kt)
- [Android/LeapAudioDemo/build.gradle.kts](Android/LeapAudioDemo/build.gradle.kts)
- [Android/LeapAudioDemo/gradle/libs.versions.toml](Android/LeapAudioDemo/gradle/libs.versions.toml)
- [Android/LeapChat/gradle/libs.versions.toml](Android/LeapChat/gradle/libs.versions.toml)
- [Android/LeapKoogAgent/gradle/libs.versions.toml](Android/LeapKoogAgent/gradle/libs.versions.toml)
- [Android/RecipeGenerator/README.md](Android/RecipeGenerator/README.md)
- [Android/RecipeGenerator/gradle/libs.versions.toml](Android/RecipeGenerator/gradle/libs.versions.toml)
- [Android/ShareAI/gradle/libs.versions.toml](Android/ShareAI/gradle/libs.versions.toml)
- [Android/SloganApp/gradle/libs.versions.toml](Android/SloganApp/gradle/libs.versions.toml)
- [Android/VLMExample/gradle/libs.versions.toml](Android/VLMExample/gradle/libs.versions.toml)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [Web/LeapVoiceAssistantDemo/.gitignore](Web/LeapVoiceAssistantDemo/.gitignore)
- [Web/LeapVoiceAssistantDemo/README.md](Web/LeapVoiceAssistantDemo/README.md)
- [Web/LeapVoiceAssistantDemo/gradle.properties](Web/LeapVoiceAssistantDemo/gradle.properties)
- [Web/LeapVoiceAssistantDemo/gradle/libs.versions.toml](Web/LeapVoiceAssistantDemo/gradle/libs.versions.toml)
- [Web/LeapVoiceAssistantDemo/gradle/wrapper/gradle-wrapper.jar](Web/LeapVoiceAssistantDemo/gradle/wrapper/gradle-wrapper.jar)
- [Web/LeapVoiceAssistantDemo/gradle/wrapper/gradle-wrapper.properties](Web/LeapVoiceAssistantDemo/gradle/wrapper/gradle-wrapper.properties)
- [Web/LeapVoiceAssistantDemo/gradlew](Web/LeapVoiceAssistantDemo/gradlew)
- [Web/LeapVoiceAssistantDemo/gradlew.bat](Web/LeapVoiceAssistantDemo/gradlew.bat)
- [Web/LeapVoiceAssistantDemo/settings.gradle.kts](Web/LeapVoiceAssistantDemo/settings.gradle.kts)
- [iOS/LeapAudioDemo/project.yml](iOS/LeapAudioDemo/project.yml)
- [iOS/LeapChatExample/LeapChatExample/ChatStore.swift](iOS/LeapChatExample/LeapChatExample/ChatStore.swift)
- [iOS/LeapChatExample/project.yml](iOS/LeapChatExample/project.yml)
- [iOS/LeapSloganExample/project.yml](iOS/LeapSloganExample/project.yml)
- [iOS/LeapVLMExample/project.yml](iOS/LeapVLMExample/project.yml)
- [iOS/README.md](iOS/README.md)
- [iOS/RecipeGenerator/project.yml](iOS/RecipeGenerator/project.yml)

</details>



This glossary defines technical terms, SDK class names, and architectural patterns specific to the **LeapSDK-Examples** repository. It serves as a reference for onboarding engineers to understand how the Liquid Inference Engine is integrated into mobile applications across iOS, Android, macOS, and Web platforms.

## Core SDK Entities

The following classes represent the primary API surface of the LeapSDK, shared across platforms.

| Entity | Description | Platform Pointers |
| :--- | :--- | :--- |
| `Leap` / `LeapClient` | The main entry point for the SDK. Used to load models and manage the engine lifecycle. | [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:33](), [README.md:68]() |
| `ModelRunner` | Manages a loaded model instance in memory. Responsible for executing inference and must be explicitly unloaded to free resources. | [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:60](), [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:15]() |
| `Conversation` | A stateful wrapper around `ModelRunner` that maintains chat history and provides the `generateResponse` API. | [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:59](), [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:14]() |
| `ChatMessage` | Data structure representing an exchange in a conversation. Contains a role and content. | [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:7](), [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:105]() |
| `ChatMessageContent` | A data type representing multimodal data. Supported types include `.text`, `.audio`, and `.image`. | [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:8](), [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:92-103]() |
| `MessageResponse` | The streaming output of a generation. Variants include `Chunk` (text), `AudioSample` (PCM data), `ReasoningChunk`, and `Complete`. | [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:9](), [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:122-146]() |

**Natural Language to Code Mapping: Generation Pipeline**

The following diagram maps high-level concepts to the specific code entities that implement them.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserPrompt"]
        B["Context/History"]
        C["AIResponse"]
    end

    subgraph "CodeEntitySpace"
        A1["ChatMessageContent.text"]
        A2["ChatMessageContent.fromUIImage"]
        B1["Conversation.history"]
        C1["MessageResponse.chunk"]
        C2["MessageResponse.audioSample"]
        D1["Conversation.generateResponse()"]
    end

    A --> A1
    A --> A2
    B --> B1
    A1 & A2 & B1 --> D1
    D1 --> C1
    D1 --> C2
    C1 --> C
    C2 --> C
```
**Sources:** [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:80-154](), [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:128-145]()

---

## Architectural Patterns

### MVI (Model-View-Intent)
The mandatory architecture for Android examples. It ensures unidirectional data flow and predictable state transitions.

*   **State**: A single immutable data class (e.g., `AudioDemoState`) representing the entire UI. [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:47-48]()
*   **Event (Intent)**: A sealed interface (e.g., `AudioDemoEvent`) representing user actions. [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:128]()
*   **SideEffect**: A one-time event (e.g., `ShowSnackbar`) handled via `SharedFlow`. [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:51-57]()

### Observable Store
The pattern used in iOS examples utilizing the `@Observable` macro (Swift 5.9+) to manage state and logic.
*   **ChatStore**: Manages model loading, message history, and the async generation stream. [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:5-12]()

**Data Flow: MVI Implementation**

```mermaid
sequenceDiagram
    participant UI as "AudioDemoScreen"
    participant VM as "AudioDemoViewModel"
    participant SDK as "LeapSDK_Conversation"

    UI->>VM: "onEvent(AudioDemoEvent.SendTextPrompt)"
    VM->>VM: "_state.update { it.copy(isGenerating = true) }"
    VM->>SDK: "conversation.generateResponse()"
    loop "Streaming"
        SDK-->>VM: "MessageResponse.Chunk"
        VM->>VM: "_state.update { append text }"
        VM-->>UI: "Collect StateFlow"
    end
    SDK-->>VM: "MessageResponse.Complete"
    VM->>VM: "_state.update { isGenerating = false }"
```
**Sources:** [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:47-87](), [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:128-145]()

---

## Model Identifiers

The examples use specific model strings to request weights from the manifest server.

*   **`LFM2.5-Audio-1.5B`**: Multimodal audio model for interleaved text and speech. [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:39]()
*   **`LFM2.5-VL-1.6B`**: Vision-Language Model used for image understanding. [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:34]()
*   **`LFM2.5-1.2B-Instruct`**: Text instruction-following model.

---

## Audio Subsystem Terms

*   **Quantization (`Q4_0`, `Q8_0`)**: Refers to the bit-precision of model weights. `Q4_0` is typically used for mobile memory constraints. [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:40](), [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:35]()
*   **PCM Float 16kHz**: The standard audio format for LeapSDK. [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:44]()
*   **Streaming Playback**: feeding `audioSample` chunks into a playback buffer as they arrive. [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:82-87]()

---

## Technical Abbreviations

*   **ANR (Application Not Responding)**: Prevented by using async operations for model loading and inference. [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:18-77]()
*   **VLM (Vision Language Model)**: A model that accepts text and images. [README.md:12]()
*   **SPM (Swift Package Manager)**: Dependency manager for iOS/macOS. [iOS/LeapChatExample/project.yml:18-21]()
*   **XcodeGen**: Tool used to generate `.xcodeproj` from `project.yml`. [iOS/LeapChatExample/project.yml:1]()

**Sources:** [README.md:1-40](), [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:29-145](), [iOS/LeapChatExample/project.yml:1-50](), [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:1-170]()