<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/LeapSDK-Examples · page 3 Android Examples · fetched 2026-11-26 -->

# Android Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [Android/LeapAudioDemo/.gitignore](Android/LeapAudioDemo/.gitignore)
- [Android/LeapAudioDemo/README.md](Android/LeapAudioDemo/README.md)
- [Android/LeapAudioDemo/app/build.gradle.kts](Android/LeapAudioDemo/app/build.gradle.kts)
- [Android/LeapAudioDemo/app/proguard-rules.pro](Android/LeapAudioDemo/app/proguard-rules.pro)
- [Android/LeapAudioDemo/build.gradle.kts](Android/LeapAudioDemo/build.gradle.kts)
- [Android/LeapAudioDemo/gradle/libs.versions.toml](Android/LeapAudioDemo/gradle/libs.versions.toml)
- [Android/LeapChat/gradle/libs.versions.toml](Android/LeapChat/gradle/libs.versions.toml)
- [Android/LeapKoogAgent/gradle/libs.versions.toml](Android/LeapKoogAgent/gradle/libs.versions.toml)
- [Android/README.md](Android/README.md)
- [Android/RecipeGenerator/gradle/libs.versions.toml](Android/RecipeGenerator/gradle/libs.versions.toml)
- [Android/ShareAI/gradle/libs.versions.toml](Android/ShareAI/gradle/libs.versions.toml)
- [Android/SloganApp/gradle/libs.versions.toml](Android/SloganApp/gradle/libs.versions.toml)
- [Android/VLMExample/.gitignore](Android/VLMExample/.gitignore)
- [Android/VLMExample/README.md](Android/VLMExample/README.md)
- [Android/VLMExample/app/.gitignore](Android/VLMExample/app/.gitignore)
- [Android/VLMExample/app/proguard-rules.pro](Android/VLMExample/app/proguard-rules.pro)
- [Android/VLMExample/app/src/main/AndroidManifest.xml](Android/VLMExample/app/src/main/AndroidManifest.xml)
- [Android/VLMExample/app/src/main/res/drawable/ic_launcher_background.xml](Android/VLMExample/app/src/main/res/drawable/ic_launcher_background.xml)
- [Android/VLMExample/app/src/main/res/drawable/ic_launcher_foreground.xml](Android/VLMExample/app/src/main/res/drawable/ic_launcher_foreground.xml)
- [Android/VLMExample/app/src/main/res/mipmap-anydpi/ic_launcher.xml](Android/VLMExample/app/src/main/res/mipmap-anydpi/ic_launcher.xml)
- [Android/VLMExample/gradle/libs.versions.toml](Android/VLMExample/gradle/libs.versions.toml)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page provides an overview of the Android example applications within the LeapSDK repository. These examples demonstrate various capabilities of the SDK, including multimodal chat, audio processing, vision-language models, and structured data generation.

All modern Android examples in this repository follow a standardized **MVI (Model-View-Intent)** architecture and utilize **Jetpack Compose** for the UI layer.

## Overview of Examples

The repository contains several distinct Android applications, each focusing on specific SDK features:

| Application | Key Features | Primary SDK APIs |
| :--- | :--- | :--- |
| **LeapChat** | Full chat UI, reasoning display, tool calling. | `Conversation`, `generateResponse` |
| **LeapAudioDemo** | Real-time audio recording and streaming playback. | `AudioRecorder`, `AudioPlayer` |
| **RecipeGenerator** | Structured JSON output for recipe data. | `@Generatable`, `setResponseFormat` |
| **VLMExample** | Image analysis using Vision-Language Models. | `ChatMessageContent.Image` |
| **SloganApp** | Basic text generation (Traditional View support). | `LeapModel.generate` |
| **ShareAI** | System-wide sharing for web summarization. | Android Intent System + SDK |
| **LeapKoogAgent** | AI Agent integration with the Koog framework. | `AgentProvider`, `Tool` |
| **YouTubeSummarizer** | Transcript fetching and TLDR generation. | `ModelRepository`, `InnerTube API` |
| **LeapVoiceAssistantDemo** | Press-and-hold voice interaction. | `VoiceAssistantWidget`, `AudioPipeline` |

For a high-level list of apps, see [README.md:25-36]().

## Shared Architecture: MVI Pattern

To ensure consistency and testability, the Android examples utilize a strict MVI (Model-View-Intent) pattern. This pattern separates the UI state from the business logic and side effects.

### Architecture Components
*   **State**: A single immutable data class representing the entire UI state [AGENTS.md:118-124]().
*   **Event**: A sealed interface representing user actions or "Intents" [AGENTS.md:127-132]().
*   **Effect**: A `SharedFlow` (often used for navigation or one-time UI events).
*   **ViewModel**: Manages the `StateFlow` and processes `Events` via an `onEvent` function [AGENTS.md:135-152]().

For a deep dive into implementation details, see **[Android Architecture: MVI Pattern](#3.1)**.

### Data Flow Diagram
The following diagram illustrates how user interactions flow through the system to the LeapSDK and back to the UI.

"MVI Data Flow and SDK Integration"
```mermaid
graph TD
    subgraph "UI_Layer[Jetpack Compose UI]"
        "Screen[Composable Screen]" -- "dispatch(MyEvent)" --> "VM[ViewModel]"
        "VM" -- "collect(MyState)" --> "Screen"
    end

    subgraph "Logic_Layer[ViewModel Logic]"
        "VM" -- "viewModelScope.launch" --> "SDK_Call[LeapClient / ModelRunner]"
        "SDK_Call" -- "Flow<MessageResponse>" --> "UpdateState[StateFlow.update]"
        "UpdateState" -- "copy()" --> "State[MyState]"
    end

    subgraph "SDK_Layer[LeapSDK Runtime]"
        "SDK_Call" -- "Inference" --> "Model[Local LLM]"
    end
```
Sources: [AGENTS.md:114-163](), [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:81-87]()

## Build System and Dependencies

The Android projects use a modern Gradle setup with **Version Catalogs** (`libs.versions.toml`) to manage dependencies across the different example modules.

### Key Build Configurations
*   **Minimum SDK**: Level 31 (Android 12) is generally required for the SDK [Android/LeapAudioDemo/app/build.gradle.kts:18-18]().
*   **Target/Compile SDK**: Level 36 [Android/LeapAudioDemo/app/build.gradle.kts:14-19]().
*   **Java Version**: JVM 11 [Android/LeapAudioDemo/app/build.gradle.kts:34-37]().
*   **Formatting**: Managed via `com.ncorti.ktfmt.gradle` using Google style [AGENTS.md:27-30]().

### Core Dependencies
The following libraries are standard across most examples:
*   **LeapSDK**: `ai.liquid.leap:leap-sdk` [Android/LeapChat/gradle/libs.versions.toml:32-32]().
*   **Model Downloader**: `ai.liquid.leap:leap-model-downloader` [Android/LeapChat/gradle/libs.versions.toml:33-33]().
*   **Serialization**: `kotlinx-serialization-json` [Android/LeapChat/gradle/libs.versions.toml:31-31]().

"Android Build Entity Space"
```mermaid
graph LR
    subgraph "Gradle_Configuration[build.gradle.kts]"
        "Plugin_App[com.android.application]"
        "Plugin_Kotlin[org.jetbrains.kotlin.android]"
        "Plugin_Compose[org.jetbrains.kotlin.plugin.compose]"
    end

    subgraph "Version_Catalog[libs.versions.toml]"
        "Lib_SDK[leap-sdk]"
        "Lib_Downloader[leap-model-downloader]"
        "Lib_Compose[androidx-ui]"
    end

    "Plugin_App" --> "Lib_SDK"
    "Plugin_Kotlin" --> "Lib_Downloader"
    "Plugin_Compose" --> "Lib_Compose"
```
Sources: [Android/LeapAudioDemo/app/build.gradle.kts:3-8](), [Android/LeapAudioDemo/gradle/libs.versions.toml:22-42]()

## Detailed Example Documentation

For detailed technical breakdowns of specific applications, refer to the following child pages:

*   **[LeapChat — Android Chat Example](#3.2)**: Details on conversation management, `ChatHistory` serialization, and tool-calling implementation.
*   **[LeapAudioDemo — Android Audio Example](#3.3)**: Technical guide on using `AudioRecorder` and `AudioPlayer` for real-time voice AI.
*   **[Additional Android Examples](#3.4)**: Coverage of `VLMExample` (Vision), `RecipeGenerator` (JSON Schema), `SloganApp`, and `ShareAI`.
*   **[LeapKoogAgent — AI Agent with Koog Framework](#3.5)**: Integration guide for using the Koog agent framework with LeapSDK.
*   **[YouTubeSummarizer — Android Video Summarizer](#3.6)**: Clean Architecture example for local LLM inference on video transcripts.
*   **[LeapVoiceAssistantDemo — Android Voice Assistant](#3.7)**: Real-time push-to-talk implementation using the `leap-ui` SDK components.

---
**Sources:**
- [README.md:25-36]()
- [AGENTS.md:114-163]()
- [Android/LeapAudioDemo/app/build.gradle.kts:12-40]()
- [Android/LeapAudioDemo/gradle/libs.versions.toml:1-50]()
- [Android/LeapAudioDemo/README.md:79-93]()

---

