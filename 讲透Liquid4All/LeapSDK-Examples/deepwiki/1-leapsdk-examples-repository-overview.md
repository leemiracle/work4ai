<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/LeapSDK-Examples · page 1 LeapSDK Examples — Repository Overview · fetched 2026-11-26 -->

# LeapSDK Examples — Repository Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [Android/LeapAudioDemo/.gitignore](Android/LeapAudioDemo/.gitignore)
- [Android/LeapAudioDemo/README.md](Android/LeapAudioDemo/README.md)
- [Android/LeapAudioDemo/app/build.gradle.kts](Android/LeapAudioDemo/app/build.gradle.kts)
- [Android/LeapAudioDemo/app/proguard-rules.pro](Android/LeapAudioDemo/app/proguard-rules.pro)
- [Android/LeapAudioDemo/build.gradle.kts](Android/LeapAudioDemo/build.gradle.kts)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



The **LeapSDK Examples** repository is a collection of reference applications designed to demonstrate the integration and capabilities of the LeapSDK for on-device AI inference. These examples showcase high-performance, private, and offline-capable AI features powered by the Liquid Inference Engine across iOS, macOS, Android, and Web platforms [README.md:1-4]().

The repository serves as a practical guide for developers to implement real-time streaming chat, audio processing, vision-language understanding, and structured data generation using local models [README.md:66-75]().

## Supported Platforms

The repository is organized by platform, each containing multiple specialized example projects.

### 📱 iOS & 🖥️ macOS Examples
Located in the `iOS/` and `macOS/` directories, these examples utilize **SwiftUI** and integrate the SDK via **Swift Package Manager** [README.md:7-23](). Projects are managed using **XcodeGen** to ensure consistent build settings and `project.yml` configurations [AGENTS.md:91-92]().
*   **LeapChatExample**: Comprehensive chat application with real-time streaming [README.md:10]().
*   **LeapAudioDemo**: Audio processing and transcription [README.md:11]().
*   **LeapVLMExample**: Vision-language model demo for image understanding [README.md:12]().
*   **LeapVoiceAssistantDemo**: Press-and-hold assistant using `VoiceAssistantWidget` [README.md:13]().

### 🤖 Android Examples
Located in the `Android/` directory, these examples are built with **Kotlin** and **Jetpack Compose** [README.md:25-36](). They follow a strict **MVI (Model-View-Intent)** architecture for state management [AGENTS.md:114-115]().
*   **LeapChat**: Full-featured chat with reasoning and tool calling [README.md:28]().
*   **LeapAudioDemo**: Streaming audio I/O with `AudioRecord` and `AudioTrack` [Android/LeapAudioDemo/README.md:103]().
*   **LeapKoogAgent**: Integration with the [Koog framework](https://docs.koog.ai) for AI agents [README.md:34]().
*   **YouTubeSummarizer**: Video summarization using Clean Architecture [Wiki ToC Section 3.6]().

### 🌐 Web Examples
Located in the `Web/` directory, these demonstrate **Kotlin/Wasm** support [README.md:38-40]().
*   **LeapVoiceAssistantDemo**: A Compose-for-Web port of the voice assistant running in the browser [README.md:40]().

**Sources:** [README.md:5-40](), [AGENTS.md:89-98](), [Android/LeapAudioDemo/README.md:79-93]()

## Core SDK Integration

The examples interact with the SDK through several high-level abstractions. On Android, the primary entry point is `LeapClient`, while model lifecycle is managed via `ModelRunner` and `LeapModelDownloader` [AGENTS.md:100-108]().

### System Component Mapping
The following diagram illustrates how the natural language concepts map to specific code entities within the SDK and Example apps.

**Diagram: SDK Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Chat Conversation"]
        B["Voice Input/Output"]
        C["Model Management"]
    end

    subgraph "Code Entity Space (Android/iOS)"
        A --> A1["ai.liquid.leap.Conversation"]
        A --> A2["ai.liquid.leap.ChatMessage"]
        A --> A3["ai.liquid.leap.Role"]
        
        B --> B1["ai.liquid.leapaudiodemo.AudioRecorder"]
        B --> B2["ai.liquid.leapaudiodemo.AudioPlayer"]
        B --> B3["ai.liquid.leap.ChatMessageContent.Audio"]
        
        C --> C1["ai.liquid.leap.LeapModelDownloader"]
        C --> C2["ai.liquid.leap.ModelRunner"]
    end
```
**Sources:** [AGENTS.md:100-108](), [Android/LeapAudioDemo/README.md:80-93]()

## Repository Structure & Conventions

The repository enforces specific coding standards to maintain high quality and consistency across platforms.

| Category | Requirement | Citation |
| :--- | :--- | :--- |
| **Formatting** | `ktfmt` with Google Style for Kotlin | [AGENTS.md:27-30]() |
| **Imports** | No star/wildcard imports | [AGENTS.md:21-24]() |
| **Strings** | Mandatory use of `res/values/strings.xml` (Android) | [AGENTS.md:34-39]() |
| **Commits** | Conventional Commits (`feat:`, `fix:`, etc.) | [AGENTS.md:47-60]() |
| **Architecture** | Unidirectional Data Flow (MVI/Observable Store) | [AGENTS.md:114-164]() |

For a deep dive into these rules and the directory layout, see **[Repository Structure and Conventions](#1.2)**.

## Getting Started Quickly

### Quick Start Commands
| Platform | Commands |
| :--- | :--- |
| **iOS** | `cd iOS/LeapSloganExample && make setup && make open` |
| **Android** | `cd Android/SloganApp && ./gradlew installDebug` |
| **Web** | `cd Web/LeapVoiceAssistantDemo && ./gradlew wasmJsBrowserDevelopmentRun` |

*Source: [README.md:44-64]()*

### Prerequisites
Android projects require environment variables for GitHub Packages authentication (`GITHUB_PACKAGES_USERNAME` and `GITHUB_PACKAGES_TOKEN`) [Android/LeapAudioDemo/README.md:38-44](). iOS projects require **XcodeGen** and **Xcode** [README.md:16]().

For detailed setup instructions, see **[Getting Started](#1.1)**.

## Architectural Overview

The following diagram bridges the gap between the UI layer and the underlying LeapSDK inference engine as implemented in the examples.

**Diagram: High-Level Architecture Flow**
```mermaid
graph LR
    subgraph "UI Layer (Compose/SwiftUI)"
        UI["Screen/View"]
        State["State (MVI/Observable)"]
    end

    subgraph "Logic Layer (ViewModel/Store)"
        VM["ViewModel/Store"]
        Event["Event/Intent"]
    end

    subgraph "SDK Layer (LeapSDK)"
        Conv["ai.liquid.leap.Conversation"]
        Model["ai.liquid.leap.ModelRunner"]
    end

    UI -- "Sends" --> Event
    Event -- "Handled by" --> VM
    VM -- "Calls" --> Conv
    Conv -- "Inference via" --> Model
    Model -- "Updates" --> State
    State -- "Renders" --> UI
```
**Sources:** [AGENTS.md:114-164](), [Android/LeapAudioDemo/README.md:80-90]()

---

