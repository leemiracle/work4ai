# Page: LeapSDK Examples — Repository Overview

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

# Page: Getting Started

# Getting Started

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
- [Android/RecipeGenerator/README.md](Android/RecipeGenerator/README.md)
- [Android/RecipeGenerator/gradle/libs.versions.toml](Android/RecipeGenerator/gradle/libs.versions.toml)
- [Android/ShareAI/gradle/libs.versions.toml](Android/ShareAI/gradle/libs.versions.toml)
- [Android/SloganApp/gradle/libs.versions.toml](Android/SloganApp/gradle/libs.versions.toml)
- [Android/VLMExample/gradle/libs.versions.toml](Android/VLMExample/gradle/libs.versions.toml)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [iOS/LeapAudioDemo/project.yml](iOS/LeapAudioDemo/project.yml)
- [iOS/LeapChatExample/LeapChatExample/ChatStore.swift](iOS/LeapChatExample/LeapChatExample/ChatStore.swift)
- [iOS/LeapChatExample/project.yml](iOS/LeapChatExample/project.yml)
- [iOS/LeapSloganExample/project.yml](iOS/LeapSloganExample/project.yml)
- [iOS/LeapVLMExample/project.yml](iOS/LeapVLMExample/project.yml)
- [iOS/README.md](iOS/README.md)
- [iOS/RecipeGenerator/project.yml](iOS/RecipeGenerator/project.yml)

</details>



This page provides a comprehensive guide for setting up the development environment and running the LeapSDK example applications on iOS, macOS, Android, and Web. The LeapSDK enables high-performance, on-device AI inference using the Liquid Inference Engine, supporting real-time streaming, structured output, and multimodal interactions [README.md:66-74]().

## Prerequisites

Before cloning the repository, ensure your development machine meets the following requirements:

### iOS & macOS Requirements
*   **Xcode**: Version 15.0 or higher (Swift 5.9+ required) [iOS/LeapChatExample/project.yml:48]().
*   **XcodeGen**: A command-line tool that generates Xcode projects from a `project.yml` file.
*   **Deployment Target**: Physical devices must run iOS 17.0+ [iOS/LeapChatExample/project.yml:7]() or macOS 15.0+.
*   **Hardware**: A physical device is recommended for performance testing of on-device models.

### Android Requirements
*   **Android Studio**: Latest stable version (Ladybug or newer recommended).
*   **JDK**: Version 17+ recommended (matches modern AGP requirements) [Android/LeapChat/gradle/libs.versions.toml:2]().
*   **Android SDK**: Minimum API Level 31 (Android 12) [Android/LeapKoogAgent/gradle/libs.versions.toml:3]().
*   **ADB**: Android Debug Bridge for device communication.

### Web Requirements
*   **Kotlin/Wasm Toolchain**: Managed via Gradle [README.md:40]().
*   **Browser**: Modern browser with `SharedArrayBuffer` and WebAssembly support (Chrome/Edge recommended for COOP/COEP compliance).

---

## Environment Setup

### 1. Repository Initialization
Clone the repository to your local machine:
```bash
git clone https://github.com/Liquid4All/LeapSDK-Examples.git
cd LeapSDK-Examples
```

### 2. Dependency Configuration
*   **iOS/macOS**: Dependencies are managed via Swift Package Manager (SPM) and declared in `project.yml` [iOS/LeapChatExample/project.yml:18-21]().
*   **Android**: Uses Gradle with Version Catalogs (`libs.versions.toml`) [Android/LeapChat/gradle/libs.versions.toml:1-40]().
*   **Web**: Uses Kotlin/Wasm and Gradle [README.md:40]().

---

## Building and Running: Apple Platforms (iOS & macOS)

The Apple examples use **XcodeGen** to manage project files, avoiding merge conflicts in `.xcodeproj` files. The LeapSDK is integrated as a remote Swift Package [iOS/LeapChatExample/project.yml:19-21]().

### Workflow
For any Apple example (e.g., `LeapChatExample`):
1.  Navigate to the project directory.
2.  Run the setup command to generate the `.xcodeproj`.
3.  Open the project in Xcode.

```bash
cd iOS/LeapChatExample
make setup && make open
```

### Build Configuration
The `project.yml` defines targets and dependencies. Note that these projects often require post-build scripts to sign nested dylibs for the inference engine [iOS/LeapChatExample/project.yml:57-69]().

**Apple Project Entity Space**

| Entity | Code Identifier | Description |
| :--- | :--- | :--- |
| **Project Spec** | `project.yml` | Defines targets, configs, and dependencies [iOS/LeapChatExample/project.yml:1]() |
| **SDK Package** | `LeapSDK` | Remote package at `github.com/Liquid4All/leap-sdk` [iOS/LeapChatExample/project.yml:19-21]() |
| **State Manager** | `ChatStore` | `@Observable` class managing model lifecycle and messages [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:5-6]() |
| **Model Loader** | `Leap.shared.load` | Entry point for downloading and initializing models [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:33-34]() |

**Sources:** [iOS/LeapChatExample/project.yml:1-95](), [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:5-77]()

---

## Building and Running: Android

Android projects are built using Gradle. Each example is a standalone project or module.

### Build Command
To install an example directly to a connected device:
```bash
cd Android/LeapChat
./gradlew installDebug
```

### Dependency Management
The SDK components (`leap-sdk` and `leap-model-downloader`) are declared in the Version Catalog and applied in the module-level build files [Android/LeapChat/gradle/libs.versions.toml:32-33]().

**Android Build Entity Space**

```mermaid
graph TD
    subgraph "Gradle Configuration"
        A["libs.versions.toml"] -- "defines" --> B["leap-sdk"]
        A -- "defines" --> C["leap-model-downloader"]
    end

    subgraph "Code Implementation"
        D["ViewModel"] -- "calls" --> E["LeapModelDownloader"]
        E -- "returns" --> F["ModelRunner"]
        G["Conversation"] -- "streams" --> H["ChatMessageContent"]
    end

    B -.-> G
    C -.-> E
```
**Sources:** [Android/LeapChat/gradle/libs.versions.toml:32-33](), [Android/LeapAudioDemo/gradle/libs.versions.toml:41-42]()

---

## Building and Running: Web

The Web example uses Kotlin/Wasm to run the Liquid Inference Engine in the browser [README.md:40]().

### Development Server
```bash
cd Web/LeapVoiceAssistantDemo
./gradlew wasmJsBrowserDevelopmentRun
```
Access the demo at `http://localhost:8080`.

---

## Running on Devices vs. Simulators

While the examples can run on simulators/emulators, physical hardware is required for production-level performance and specific sensors.

### Comparison Table

| Feature | Simulator / Emulator | Real Device |
| :--- | :--- | :--- |
| **Inference Speed** | Slow (CPU bound) | Fast (NPU/GPU optimized) |
| **Audio Recording** | Limited/Unstable | Supported (Requires `NSMicrophoneUsageDescription`) [iOS/LeapAudioDemo/project.yml:50]() |
| **VLM / Camera** | Simulated | Supported (Requires hardware acceleration) |
| **Memory** | Shared with Host | Restricted (Requires `contextSize` optimization) [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:36-38]() |

---

## Data Flow: Initialization to Inference

The following diagram illustrates the standard initialization sequence shared across platforms when a user starts an example app.

**System Initialization Sequence**

```mermaid
sequenceDiagram
    participant U as "User"
    participant VM as "ChatStore / ViewModel"
    participant SDK as "LeapSDK (Leap.load)"
    participant CR as "Conversation"

    U->>VM: "Start App"
    VM->>SDK: "load(model: 'LFM2.5-VL-1.6B', ...)" [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:33-34]
    SDK-->>VM: "Progress (0.0 - 1.0)" [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:39-40]
    SDK->>VM: "Return ModelRunner" [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:57]
    VM->>CR: "Initialize(modelRunner)" [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:58]
    U->>VM: "Send Message" [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:80]
    VM->>CR: "generateResponse(message)" [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:119]
    CR-->>VM: "AsyncStream<MessageResponse>" [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:121]
    VM->>U: "Update UI with Chunks" [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:126]
```
**Sources:** [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:17-154](), [README.md:68-72]()

---

# Page: Repository Structure and Conventions

# Repository Structure and Conventions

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
- [Android/LeapAudioDemo/gradle/libs.versions.toml](Android/LeapAudioDemo/gradle/libs.versions.toml)
- [Android/LeapChat/gradle/libs.versions.toml](Android/LeapChat/gradle/libs.versions.toml)
- [Android/LeapKoogAgent/gradle/libs.versions.toml](Android/LeapKoogAgent/gradle/libs.versions.toml)
- [Android/RecipeGenerator/gradle/libs.versions.toml](Android/RecipeGenerator/gradle/libs.versions.toml)
- [Android/ShareAI/gradle/libs.versions.toml](Android/ShareAI/gradle/libs.versions.toml)
- [Android/SloganApp/gradle/libs.versions.toml](Android/SloganApp/gradle/libs.versions.toml)
- [Android/VLMExample/gradle/libs.versions.toml](Android/VLMExample/gradle/libs.versions.toml)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page details the organizational structure of the `LeapSDK-Examples` repository, the coding standards enforced across platforms, and the contribution guidelines for developers and AI agents.

## Directory Layout

The repository is organized by platform, with each top-level directory containing independent example projects that demonstrate specific capabilities of the LeapSDK.

| Directory | Platform | Build System | Key Components |
|:---|:---|:---|:---|
| `iOS/` | Apple iOS | XcodeGen + SPM | `project.yml`, `Makefile`, Swift files |
| `macOS/` | Apple macOS | XcodeGen + SPM | `project.yml`, `Makefile`, AppKit/SwiftUI |
| `Android/` | Android | Gradle | `build.gradle.kts`, Version Catalogs, Kotlin |
| `Web/` | Web (Kotlin/Wasm) | Gradle + WasmJs | `wasmJs` target, Compose-for-Web |

### Per-Example Folder Conventions
Each example application follows a consistent internal structure to ensure portability:
*   **iOS/macOS Examples**: Located in `iOS/` and `macOS/` [AGENTS.md:90-90](). Projects use `project.yml` for Xcode project generation to avoid tracking brittle `.xcodeproj` files in git [AGENTS.md:91-91]().
*   **Android Examples**: Located in `Android/` [AGENTS.md:95-95](). These are standard Gradle modules built with Kotlin and Jetpack Compose [AGENTS.md:96-96]().
*   **Web Examples**: Located in `Web/`, utilizing the `wasmJs` target for Kotlin/Wasm [README.md:38-40]().

### SDK Integration Points
The examples link to the LeapSDK using platform-specific mechanisms:
*   **iOS/macOS**: Integrated via Swift Package Manager (SPM) [AGENTS.md:92-92]().
*   **Android**: Integrated via Gradle dependencies defined in version catalogs (`libs.versions.toml`) [Android/LeapChat/gradle/libs.versions.toml:32-33]().
*   **Web**: Integrated via the Kotlin/Wasm toolchain and local inference engine binaries [README.md:68-75]().

**Sources:** [README.md:7-40](), [AGENTS.md:89-97](), [Android/LeapChat/gradle/libs.versions.toml:32-33]()

---

## Code Style and Formatting

To maintain a unified codebase, specific rules are enforced for imports, formatting, and resource management.

### Import Rules
*   **No Star Imports**: Wildcard imports (e.g., `import androidx.compose.*`) are strictly prohibited across all platforms to maintain build performance and avoid namespace collisions [AGENTS.md:21-24]().
*   **Explicit Types**: Prefer explicit type declarations when it improves code clarity for complex SDK types [AGENTS.md:40-40]().

### Android-Specific Rules
*   **Kotlin Formatting**: All Kotlin code must be formatted using `ktfmt` with the **Google style** configuration [AGENTS.md:27-29](). This is enforced via the `com.ncorti.ktfmt.gradle` plugin [Android/LeapAudioDemo/app/build.gradle.kts:7-10]().
*   **String Resources**: Hardcoded strings are forbidden for user-facing text. All UI text, error messages, and accessibility descriptions must use Android string resources (`R.string`) [AGENTS.md:34-38]().
*   **Version Catalog**: Dependencies must be managed in `gradle/libs.versions.toml` to ensure version consistency across all example modules [Android/LeapAudioDemo/gradle/libs.versions.toml:1-56]().

### General Safety
*   **Null Safety**: Avoid the force-unwrap operator (`!!`). Use safe calls or proper null handling instead [AGENTS.md:41-41]().
*   **File Ending**: All source files must end with a newline character [AGENTS.md:33-33]().

**Sources:** [AGENTS.md:18-43](), [Android/LeapAudioDemo/app/build.gradle.kts:7-10](), [Android/LeapAudioDemo/gradle/libs.versions.toml:1-56]()

---

## Commit Guidelines

The repository follows the **Conventional Commits** specification to ensure a readable and machine-parseable git history.

### Format
```text
<type>: <description>

[optional body explaining the change and why]

[optional breaking changes section]
```
[AGENTS.md:48-55]()

### Types
*   `feat:`: New features (e.g., adding a new example app) [AGENTS.md:58-58]().
*   `fix:`: Bug fixes [AGENTS.md:59-59]().
*   `refactor:`: Code changes that neither fix a bug nor add a feature [AGENTS.md:60-60]().
*   `test:`: Adding or updating tests [AGENTS.md:61-61]().
*   `docs:`: Documentation updates [AGENTS.md:62-62]().
*   `chore:`: Maintenance tasks like updating dependencies [AGENTS.md:64-64]().

**Sources:** [AGENTS.md:45-80]()

---

## Architectural Conventions

The repository enforces specific patterns to ensure consistency across the diverse set of examples.

### Android: MVI (Model-View-Intent)
All Android examples must use the MVI pattern for UI state management to ensure unidirectional data flow and predictable state transitions [AGENTS.md:114-115]().

**MVI Data Flow and Entity Mapping**
The following diagram maps the MVI concepts to the specific Kotlin entities used in the examples:

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User Interaction"]
        AppState["Current UI State"]
        Logic["Business Logic"]
    end

    subgraph "Code Entity Space"
        Event["Sealed Interface: MyEvent"]
        State["Data Class: MyState"]
        VM["ViewModel: MyViewModel"]
        Screen["Composable: MyScreen"]
    end

    UserAction -->|triggers| Event
    Event -->|handled by| VM
    VM -->|updates| State
    State -->|rendered by| Screen
    Screen -->|emits| Event
```

### Type Safety with Sealed Classes
The codebase extensively uses `sealed interface` and `sealed class` for:
*   **Events**: To ensure exhaustive `when` expressions in ViewModels [AGENTS.md:166-167]().
*   **SDK Responses**: `MessageResponse` (Chunk, AudioSample, Complete, etc.) [AGENTS.md:107-107]().
*   **Chat Content**: `ChatMessageContent` (Text, Audio, Image) [AGENTS.md:106-106]().

**Sources:** [AGENTS.md:114-132](), [AGENTS.md:165-169]()

---

## Concurrency and Resource Management

### Coroutine Strategy
Android examples use Kotlin Coroutines with specific dispatchers to prevent UI blocking:
*   `Dispatchers.IO`: For file I/O, networking, and audio operations [AGENTS.md:177-177]().
*   `Dispatchers.Default`: For CPU-intensive inference processing [AGENTS.md:178-178]().
*   `Dispatchers.Main`: For UI updates (automatically handled in `ViewModel` scopes) [AGENTS.md:179-179]().

### Resource Cleanup
To prevent memory leaks and `AudioTrack` errors, examples must implement synchronous cleanup. In Android ViewModels, this is often handled in `onCleared()` using `runBlocking` to ensure resources are released before the scope is fully cancelled [AGENTS.md:218-224](), [AGENTS.md:250-250]().

**Audio Resource Lifecycle**
This diagram illustrates the relationship between the SDK and the hardware-level audio components:

```mermaid
graph LR
    subgraph "Hardware/OS"
        Mic["Microphone (AudioRecord)"]
        Speaker["Speaker (AudioTrack)"]
    end

    subgraph "SDK Entities"
        Recorder["AndroidAudioRecorder"]
        Player["AndroidAudioPlayer"]
        Conv["Conversation"]
    end

    Mic -->|PCM 16kHz| Recorder
    Recorder -->|ChatMessageContent.Audio| Conv
    Conv -->|MessageResponse.AudioSample| Player
    Player -->|Stream/Static| Speaker
```

**Sources:** [AGENTS.md:173-180](), [AGENTS.md:217-250]()

---

## Contributor Guide (AGENTS.md)
The `AGENTS.md` file serves as the primary source of truth for development standards. It includes:
*   **Common Pitfalls**: Guidance on avoiding race conditions and async cleanup issues [AGENTS.md:217-234]().
*   **SDK Entry Points**: Identification of `LeapClient`, `ModelRunner`, and `LeapModelDownloader` as key classes [AGENTS.md:101-108]().
*   **Testing Philosophy**: Emphasis on "no-mock" testing using fakes for infrastructure dependencies like audio recording and playback [AGENTS.md:13-13]().

**Sources:** [AGENTS.md:1-15]()

---

# Page: LeapSDK Core Concepts

# LeapSDK Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [Android/LeapAudioDemo/.gitignore](Android/LeapAudioDemo/.gitignore)
- [Android/LeapAudioDemo/README.md](Android/LeapAudioDemo/README.md)
- [Android/LeapAudioDemo/app/build.gradle.kts](Android/LeapAudioDemo/app/build.gradle.kts)
- [Android/LeapAudioDemo/app/proguard-rules.pro](Android/LeapAudioDemo/app/proguard-rules.pro)
- [Android/LeapAudioDemo/build.gradle.kts](Android/LeapAudioDemo/build.gradle.kts)
- [Android/RecipeGenerator/README.md](Android/RecipeGenerator/README.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [iOS/LeapAudioDemo/project.yml](iOS/LeapAudioDemo/project.yml)
- [iOS/LeapChatExample/LeapChatExample/ChatStore.swift](iOS/LeapChatExample/LeapChatExample/ChatStore.swift)
- [iOS/LeapChatExample/project.yml](iOS/LeapChatExample/project.yml)
- [iOS/LeapSloganExample/project.yml](iOS/LeapSloganExample/project.yml)
- [iOS/LeapVLMExample/project.yml](iOS/LeapVLMExample/project.yml)
- [iOS/README.md](iOS/README.md)
- [iOS/RecipeGenerator/project.yml](iOS/RecipeGenerator/project.yml)

</details>



This page provides a high-level overview of the LeapSDK API surface used across all example applications in this repository. LeapSDK enables on-device AI inference using the Liquid Inference Engine, providing a unified interface for chat, multimodal input (vision/audio), and structured data generation on both iOS and Android.

### System Architecture Overview

The following diagram illustrates how natural language concepts map to specific code entities within the LeapSDK ecosystem.

**Conceptual to Code Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'The Model'"]
        B["'A Chat'"]
        C["'User Prompt'"]
        D["'AI Response'"]
    end

    subgraph "Code Entity Space"
        A1["ModelRunner"]
        B1["Conversation"]
        C1["ChatMessage"]
        D1["MessageResponse"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1

    A1 -->|manages| B1
    B1 -->|processes| C1
    B1 -->|streams| D1
```

**Sources:** [AGENTS.md:101-107](), [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:14-16]()

---

## Key API Entities

Every example application interacts with the same set of core classes to perform inference.

| Class Name | Responsibility | Platform Implementation |
|:---|:---|:---|
| `LeapClient` | SDK entry point for initializing the engine. | [AGENTS.md:102]() |
| `ModelRunner` | Manages the lifecycle of a specific model (loading/unloading). | [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:15](), [AGENTS.md:103]() |
| `Conversation` | Tracks chat history and manages context for inference. | [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:58](), [AGENTS.md:104]() |
| `ChatMessage` | Represents a single turn in a conversation (User, Assistant, System, or Tool). | [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:105](), [AGENTS.md:105]() |
| `ChatMessageContent` | Multimodal container for `Text`, `Audio`, or `Image` data. | [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:102-105](), [AGENTS.md:106]() |
| `MessageResponse` | A sealed type representing stream updates (Chunks, AudioSamples, or Completion). | [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:122-147](), [AGENTS.md:107]() |

---

## Model Lifecycle: Download, Load, and Unload

Before inference can occur, models must be acquired and loaded into memory. LeapSDK uses a manifest-based system to download specific model variants (e.g., `LFM2.5-VL-1.6B` or `LFM2.5-Audio-1.5B`) with specified quantization levels (e.g., `Q4_0`).

- **Acquisition**: Models are automatically resolved via a manifest and cached in the app's local storage [iOS/README.md:241]().
- **Android**: Uses `LeapModelDownloader` to handle background downloads with progress notifications [AGENTS.md:108]().
- **iOS/macOS**: Uses `Leap.shared.load` with a progress closure to track acquisition and memory loading [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:33-55]().
- **Cleanup**: It is critical to manage the `ModelRunner` lifecycle to free up significant device memory, typically in `onCleared()` (Android) or `deinit` (iOS).

For details, see [Model Lifecycle: Download, Load, and Unload](#2.1).

**Sources:** [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:33-55](), [iOS/README.md:233-241](), [AGENTS.md:108]()

---

## Conversation and Streaming Inference

Inference is performed through the `Conversation` object. Instead of returning a single block of text, the SDK utilizes streaming to provide a responsive user experience.

**Inference Data Flow**

```mermaid
sequenceDiagram
    participant UI as "UI Component"
    participant C as "Conversation"
    participant MR as "ModelRunner"

    UI->>C: "generateResponse(ChatMessage)"
    C->>MR: "process tokens"
    loop "Streaming"
        MR-->>UI: "MessageResponse.chunk"
        MR-->>UI: "MessageResponse.audioSample"
        MR-->>UI: "MessageResponse.reasoningChunk"
    end
    MR-->>UI: "MessageResponse.complete"
```

The response is handled as a `Flow` in Kotlin or an `AsyncThrowingStream` in Swift (via SKIE interop), allowing the UI to append text or play audio samples as they are generated [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:119-147]().

For details, see [Conversation and Streaming Inference](#2.2).

**Sources:** [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:119-147](), [iOS/README.md:142-155](), [AGENTS.md:205-216]()

---

## Constrained Generation (Structured Output)

LeapSDK supports "Constrained Generation," which forces the model to follow a specific JSON schema. This is essential for applications like the `RecipeGenerator` or `LeapSloganExample` where the output must be programmatically parsed.

- **Macros**: iOS examples use `@Generatable` and `@Guide` macros to automatically generate the necessary JSON schemas from Swift `Codable` structures [iOS/README.md:159-181]().
- **Options**: The schema is passed via `GenerationOptions.jsonSchemaConstraint` during the response generation call [iOS/README.md:184-185]().
- **Parsing**: The final string result is decoded into a type-safe object using standard platform tools like `JSONDecoder` [iOS/README.md:203]().

For details, see [Constrained Generation (Structured Output)](#2.3).

**Sources:** [iOS/README.md:159-204](), [Android/RecipeGenerator/README.md:8-11]()

---

# Page: Model Lifecycle: Download, Load, and Unload

# Model Lifecycle: Download, Load, and Unload

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [Android/LeapAudioDemo/.gitignore](Android/LeapAudioDemo/.gitignore)
- [Android/LeapAudioDemo/README.md](Android/LeapAudioDemo/README.md)
- [Android/LeapAudioDemo/app/build.gradle.kts](Android/LeapAudioDemo/app/build.gradle.kts)
- [Android/LeapAudioDemo/app/proguard-rules.pro](Android/LeapAudioDemo/app/proguard-rules.pro)
- [Android/LeapAudioDemo/build.gradle.kts](Android/LeapAudioDemo/build.gradle.kts)
- [Android/LeapChat/app/build.gradle.kts](Android/LeapChat/app/build.gradle.kts)
- [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt](Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt)
- [Android/LeapChat/settings.gradle.kts](Android/LeapChat/settings.gradle.kts)
- [Android/ShareAI/app/build.gradle.kts](Android/ShareAI/app/build.gradle.kts)
- [Android/ShareAI/app/src/main/java/com/leap/shareai/screens/SummaryAppScreenUI.kt](Android/ShareAI/app/src/main/java/com/leap/shareai/screens/SummaryAppScreenUI.kt)
- [Android/ShareAI/settings.gradle.kts](Android/ShareAI/settings.gradle.kts)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift](iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift)
- [iOS/LeapSloganExample/LeapSloganExample/SloganGeneratable.swift](iOS/LeapSloganExample/LeapSloganExample/SloganGeneratable.swift)
- [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift](iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift)
- [iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift](iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift)

</details>



The LeapSDK manages the lifecycle of Large Language Models (LLMs) on-device, covering the transition from remote manifest-based downloading to memory-resident execution and eventual graceful disposal. Because models can range from several hundred megabytes to multiple gigabytes, the SDK provides robust mechanisms for progress tracking and asynchronous management to ensure a smooth user experience.

## Acquisition: Manifest-Based Downloading

LeapSDK uses a manifest-based approach where models are identified by a `model` name and a `quantization` type (e.g., `Q4_0`, `Q8_0`). This abstraction allows the SDK to resolve the necessary file chunks and configurations automatically.

### Android Implementation: LeapModelDownloader
On Android, the `LeapModelDownloader` class handles the background transfer and status querying. It integrates with the Android system to provide optional persistent notifications during the download process [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt:8-9]().

*   **Status Querying**: Before initiating a download, apps can use the downloader to check if the model is already present locally.
*   **Progress Tracking**: The downloader provides progress updates that can be observed to update the UI, such as showing percentage completion in a status bar [Android/LeapAudioDemo/README.md:56-56]().
*   **Notification Config**: Developers can customize the foreground service notifications using `LeapModelDownloaderNotificationConfig` [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt:9-9]().

### iOS Implementation: Leap.load
On iOS, the download logic is encapsulated within the `Leap.shared.load` method [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift:34-34]().

*   **Async Loading**: `Leap.shared.load` is an `async` function that returns a `ModelRunner` upon successful completion [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift:34-48]().
*   **Progress Closure**: It accepts a `progress` closure that provides `progress` (0.0 to 1.0) and `speed` metrics, allowing UI updates on the `@MainActor` [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift:37-47]().

### Model Lifecycle Flow: Natural Language to Code Entities

The following diagram maps the conceptual lifecycle stages to the specific SDK entities used in both platforms.

**Model Acquisition Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Intent"
        A["'I want to use LFM2.5-Audio'" ]
        B["'Show me download progress'" ]
        C["'Run the model now'" ]
    end

    subgraph "Code Entity Space (Android)"
        A1["LeapModelDownloader instance"]
        B1["Progress observation"]
        C1["LeapModelDownloader.loadModel()"]
    end

    subgraph "Code Entity Space (iOS)"
        A2["Leap.shared.load(model:quantization:)"]
        B2["Leap.shared.load progress closure"]
        C2["ModelRunner instance"]
    end

    A --> A1
    A --> A2
    B --> B1
    B --> B2
    C --> C1
    C --> C2
    
    A1 -.-> C1
    A2 -.-> C2
```
**Sources:** [AGENTS.md:108-108](), [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt:8-9](), [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift:34-48]().

---

## Loading and Initialization

Once a model is downloaded, it must be loaded into memory. This process involves initializing the `ModelRunner`, which serves as the execution engine for the specific model weights [AGENTS.md:103-103]().

| Feature | Android Entity | iOS Entity |
| :--- | :--- | :--- |
| **Primary Entry Point** | `LeapModelDownloader.loadModel()` | `Leap.shared.load()` |
| **Resulting Object** | `ModelRunner` | `ModelRunner` |
| **Configuration** | `LiquidInferenceEngineManifestOptions` | `LiquidInferenceEngineManifestOptions` |
| **Memory Constraints** | `contextSize` (e.g., 1024) | `contextSize` / `nGpuLayers` |

### Configuration Options
Developers can tune engine performance during the load phase. For example, setting `contextSize` to 1024 is common for audio models to save memory [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:55-58](). On iOS, `nGpuLayers` can be set to 0 to force CPU execution if necessary [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:57-57]().

**Entity Association: Model Loading**
```mermaid
graph LR
    subgraph "SDK Core"
        MR["ModelRunner"]
        CV["Conversation"]
    end

    subgraph "Android Context"
        LMD["LeapModelDownloader"]
        LMD -- "loadModel()" --> MR
    end

    subgraph "iOS Context"
        L["Leap.shared"]
        L -- "load()" --> MR
    end

    MR -- "Conversation(modelRunner:history:)" --> CV
```
**Sources:** [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:52-75](), [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift:34-55](), [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt:85-85]().

---

## Graceful Unloading and Cleanup

Models occupy significant system resources (VRAM/RAM). Failure to unload them properly can lead to Application Not Responding (ANR) errors or system-initiated process termination.

### Safe Async Unloading
The `ModelRunner.unload()` method is an asynchronous operation. It must be called when the model is no longer needed, typically when the owner (Activity, ViewModel, or Store) is being destroyed.

#### Android: `onDestroy()` and `onCleared()`
In Android Activities, cleanup should occur in `onDestroy()`. To avoid blocking the Main thread, the `unload()` call is launched within the `lifecycleScope` [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt:116-119]().

> **Warning**: Avoid `runBlocking` in production code. While `runBlocking` is sometimes acceptable in `onCleared()` for final cleanup when a scope is already cancelled, preferred practice is to use a dedicated cleanup scope [AGENTS.md:247-251]().

#### iOS: Task Cancellation
On iOS, active generation tasks should be explicitly cancelled to stop the engine immediately before the store or view is dismissed [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift:75-78]().

### Summary of Lifecycle Methods

| Action | Android (Kotlin) | iOS (Swift) |
| :--- | :--- | :--- |
| **Check Presence** | `downloader.queryStatus(...)` | (Implicit in `Leap.shared.load`) |
| **Download/Load** | `downloader.loadModel(...)` | `Leap.shared.load(...)` |
| **Stop Generation** | `Job.cancel()` | `Task.cancel()` |
| **Unload Weights** | `modelRunner.unload()` | `modelRunner` release / `unload()` |

**Sources:** [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt:116-119](), [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift:75-78](), [AGENTS.md:103-108]().

---

# Page: Conversation and Streaming Inference

# Conversation and Streaming Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [Android/LeapAudioDemo/.gitignore](Android/LeapAudioDemo/.gitignore)
- [Android/LeapAudioDemo/README.md](Android/LeapAudioDemo/README.md)
- [Android/LeapAudioDemo/app/build.gradle.kts](Android/LeapAudioDemo/app/build.gradle.kts)
- [Android/LeapAudioDemo/app/proguard-rules.pro](Android/LeapAudioDemo/app/proguard-rules.pro)
- [Android/LeapAudioDemo/build.gradle.kts](Android/LeapAudioDemo/build.gradle.kts)
- [Android/LeapChat/app/build.gradle.kts](Android/LeapChat/app/build.gradle.kts)
- [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt](Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt)
- [Android/LeapChat/settings.gradle.kts](Android/LeapChat/settings.gradle.kts)
- [Android/RecipeGenerator/README.md](Android/RecipeGenerator/README.md)
- [Android/ShareAI/app/build.gradle.kts](Android/ShareAI/app/build.gradle.kts)
- [Android/ShareAI/app/src/main/java/com/leap/shareai/screens/SummaryAppScreenUI.kt](Android/ShareAI/app/src/main/java/com/leap/shareai/screens/SummaryAppScreenUI.kt)
- [Android/ShareAI/settings.gradle.kts](Android/ShareAI/settings.gradle.kts)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [iOS/LeapAudioDemo/project.yml](iOS/LeapAudioDemo/project.yml)
- [iOS/LeapChatExample/LeapChatExample/ChatStore.swift](iOS/LeapChatExample/LeapChatExample/ChatStore.swift)
- [iOS/LeapChatExample/project.yml](iOS/LeapChatExample/project.yml)
- [iOS/LeapSloganExample/project.yml](iOS/LeapSloganExample/project.yml)
- [iOS/LeapVLMExample/project.yml](iOS/LeapVLMExample/project.yml)
- [iOS/README.md](iOS/README.md)
- [iOS/RecipeGenerator/project.yml](iOS/RecipeGenerator/project.yml)

</details>



This page explains the `Conversation` abstraction in LeapSDK, the multimodal message structures used for input, and the streaming inference API for handling real-time model responses on Android, iOS, and macOS.

## Conversation Abstraction

The `Conversation` class is the primary interface for maintaining stateful interactions with a model. It manages chat history and provides the entry point for generating responses.

*   **Initialization**: A `Conversation` requires a loaded `ModelRunner` and an initial history (which can be empty or contain a system prompt) [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:58]().
*   **State Management**: It tracks the context of the chat, allowing for multi-turn dialogues where the model remembers previous exchanges.
*   **Persistence**: On Android, the conversation history can be serialized to JSON for state restoration during activity recreation [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt:92-94]().

### ChatMessage and ChatMessageContent

LeapSDK uses a multimodal message format. A `ChatMessage` consists of a `role` (system, user, assistant, or tool) and a list of `ChatMessageContent` items [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt:105-106]().

| Content Type | Description | Creation Method (iOS/Android) |
| :--- | :--- | :--- |
| **Text** | Standard string-based prompt. | `ChatMessageContent.text(String)` [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:102]() |
| **Image** | Vision input for VLMs. | `ChatMessageContent.fromUIImage(UIImage)` [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:92]() |
| **Audio** | PCM float samples for audio models. | `ChatMessageContent.fromFloatSamples(samples, sampleRate)` |

**Sources:**
- [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt:7-15]()
- [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:87-105]()
- [AGENTS.md:105-107]()

---

## Streaming Inference API

The SDK provides a streaming API to receive model output as it is generated. This is essential for low-latency user experiences, token-by-token rendering, and real-time audio playback.

### Platform-Specific Implementations

| Feature | Android (Kotlin) | iOS / macOS (Swift) |
| :--- | :--- | :--- |
| **Return Type** | `Flow<MessageResponse>` | `AsyncThrowingStream<MessageResponse, Error>` |
| **Function** | `conversation.generateResponse(message)` | `conversation.generateResponse(message:)` [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:119]() |
| **Consumption** | `collect { ... }` or `onEach { ... }` | `for try await ... in` [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:121]() |

### MessageResponse Variants

The `MessageResponse` is a sealed interface (Android) or bridged enum (iOS) representing different types of data emitted by the model during a single inference stream.

1.  **`Chunk`**: A string fragment of the assistant's text response [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:125-126]().
2.  **`ReasoningChunk`**: Thought-process fragments from models that support explicit reasoning (e.g., LFM-3B-Reasoning) [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:123-124]().
3.  **`AudioSample`**: Raw PCM float samples for real-time audio playback [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:127-128]().
4.  **`FunctionCalls`**: Structured data indicating the model wants to execute tools [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:144-145]().
5.  **`Complete`**: The final event containing the full `MessageCompletion` object, including the final message and the `finishReason` [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:129-142]().

**Sources:**
- [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:121-147]()
- [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt:15-16]()
- [AGENTS.md:107]()

---

## Data Flow: Natural Language to Code Entity Space

The following diagrams illustrate how user interactions in natural language are translated into SDK entities and processed through the streaming pipeline.

### Text and Image Inference Flow (LeapChatExample)

This diagram shows the path from a user's multimodal input to the streaming text display in the iOS Chat example.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'What is in this image?' + UIImage"]
    end

    subgraph "Code Entity Space (iOS)"
        UI["SwiftUI View (ChatInputView)"]
        Store["ChatStore (Observable)"]
        Content["ChatMessageContent (.fromUIImage)"]
        Msg["ChatMessage_withArray (role: .user)"]
        Conv["Conversation Object"]
        Stream["generateResponse() -> AsyncThrowingStream"]
    end

    UserPrompt --> UI
    UI --> Store
    Store -- "ChatMessageContent.fromUIImage()" --> Content [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:92]
    Content --> Msg [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:105]
    Msg -- "conversation.generateResponse()" --> Conv [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:119]
    Conv --> Stream
    Stream -- "MessageResponse.chunk" --> Store [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:125]
    Store -- "currentAssistantMessage" --> UI
```

**Sources:**
- [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:80-147]()
- [iOS/LeapChatExample/project.yml:24-50]()

### Android Inference Collection (LeapChat)

This diagram highlights the collection of the Kotlin Flow within the Android `MainActivity`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        TextIn["User Typed Text"]
    end

    subgraph "Code Entity Space (Android)"
        Activity["MainActivity"]
        SDK["LeapClient / Conversation"]
        Flow["Flow<MessageResponse>"]
        
        subgraph "Coroutine Scope"
            Collect["flow.collect() / .onEach()"]
            Update["MutableLiveData.postValue()"]
        end
        
        UI["Compose UI (ChatHistory)"]
    end

    TextIn --> Activity
    Activity -- "generateResponse()" --> SDK [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt:85]
    SDK --> Flow
    Flow --> Collect
    Collect --> Update
    Update --> UI
```

**Sources:**
- [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt:61-90]()
- [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt:156-172]()

---

## Implementation Details

### Handling the Stream on Android
In Android examples, the `generateResponse` flow is collected within the `lifecycleScope` or `viewModelScope`. Operators like `onEach` are used to update UI state with new chunks, while `catch` handles inference errors [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt:61-64]().

### Handling the Stream on iOS
On iOS, the `AsyncThrowingStream` is iterated using a `for try await` loop. Because these updates affect the UI, they are performed within a `Task` (often marked `@MainActor`) initiated from an `@Observable` store [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:121-147](). The `onEnum(of:)` utility is used to switch over the `MessageResponse` variants provided by the SKIE interop layer [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:122]().

### Structured Output (Constrained Generation)
To force the model to emit a specific format (like JSON), a `GenerationOptions` object is passed to `generateResponse`. This is typically used in conjunction with the `@Generatable` macro on iOS to define the schema [iOS/README.md:157-181]().

**Sources:**
- [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:121-147]()
- [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt:57-66]()
- [iOS/README.md:142-154]()

---

# Page: Constrained Generation (Structured Output)

# Constrained Generation (Structured Output)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/RecipeGenerator/app/build.gradle.kts](Android/RecipeGenerator/app/build.gradle.kts)
- [Android/RecipeGenerator/app/src/main/AndroidManifest.xml](Android/RecipeGenerator/app/src/main/AndroidManifest.xml)
- [Android/RecipeGenerator/app/src/main/java/ai/liquid/recipegenerator/MainActivity.kt](Android/RecipeGenerator/app/src/main/java/ai/liquid/recipegenerator/MainActivity.kt)
- [Android/RecipeGenerator/settings.gradle.kts](Android/RecipeGenerator/settings.gradle.kts)
- [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift](iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift)
- [iOS/LeapSloganExample/LeapSloganExample/SloganGeneratable.swift](iOS/LeapSloganExample/LeapSloganExample/SloganGeneratable.swift)
- [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift](iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift)
- [iOS/RecipeGenerator/RecipeGenerator/ContentView.swift](iOS/RecipeGenerator/RecipeGenerator/ContentView.swift)
- [iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift](iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift)
- [iOS/RecipeGenerator/RecipeGenerator/Models/Recipe.swift](iOS/RecipeGenerator/RecipeGenerator/Models/Recipe.swift)

</details>



Constrained generation (also known as Structured Output) allows developers to force a Large Language Model (LLM) to emit data that strictly adheres to a specific format, typically a JSON schema. This is critical for building reliable applications where the AI's output must be parsed programmatically into code entities like structs or data classes.

The LeapSDK provides two primary ways to achieve this: a macro-based approach for source-built environments and a protocol-based approach for binary SDK distributions.

## Architectural Overview

The structured output pipeline bridges the gap between natural language prompts and strongly-typed objects. The SDK achieves this by injecting the schema into the model's sampling process, ensuring that every token generated contributes to a valid JSON string matching the defined structure.

### Data Flow: From Prompt to Object

"Natural Language Space to Code Entity Space"

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Prompt / Description"] --> B["System Prompt"]
    end

    subgraph "LeapSDK Core"
        B --> C["GenerationOptions"]
        D["@Generatable / GeneratableType"] --> C
        C --> E["ModelRunner / Conversation"]
        E["Conversation"] --> F["Constrained Token Sampling"]
    end

    subgraph "Code Entity Space"
        F --> G["JSON String Stream"]
        G --> H["JSONDecoder / kotlinx.serialization"]
        H --> I["Typed Object (e.g., Recipe, SloganResponse)"]
    end

    style I stroke-width:2px
```

**Sources:** [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift:110-154](), [iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift:61-102]()

---

## Defining Schemas

### 1. Macro-based Approach (@Generatable / @Guide)
When building from source, LeapSDK provides Swift macros and Kotlin annotations to define schemas directly on data structures. This is the most ergonomic method as it automatically generates the underlying JSON schema.

- **`@Generatable`**: Applied to the class or struct to mark it as a target for structured output. It accepts a description string used to guide the model's context [iOS/LeapSloganExample/LeapSloganExample/SloganGeneratable.swift:6]().
- **`@Guide`**: Applied to individual properties to provide descriptions that help the model understand the purpose of each field [iOS/LeapSloganExample/LeapSloganExample/SloganGeneratable.swift:8-23]().

**iOS Example (Swift):**
The `SloganResponse` struct uses these macros to define a marketing slogan schema [iOS/LeapSloganExample/LeapSloganExample/SloganGeneratable.swift:6-25]().

### 2. Manual Conformance (GeneratableType)
For environments where macros are not available (such as some binary SDK distributions), developers can use the `GeneratableType` protocol. This requires providing a manual `jsonSchema()` implementation. In the `LeapSloganExample`, the `SloganResponse` (via macro expansion) provides `SloganResponse.jsonSchema()` to the `GenerationOptions` [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift:123]().

**Sources:** [iOS/LeapSloganExample/LeapSloganExample/SloganGeneratable.swift:1-25](), [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift:122-123]()

---

## Implementation in Code

To trigger constrained generation, you must configure `GenerationOptions` and pass it to the `generateResponse` method of a `Conversation`.

### iOS Implementation (SloganStore)
In the `SloganStore`, the `GenerationOptions` object is initialized and the `jsonSchemaConstraint` is set [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift:122-123]().

```mermaid
sequenceDiagram
    participant UI as SloganStore
    participant SDK as Conversation
    participant Model as LFM2.5-1.2B-Instruct

    UI->>SDK: GenerationOptions.jsonSchemaConstraint = SloganResponse.jsonSchema()
    UI->>SDK: generateResponse(message, options)
    loop Token Generation
        Model-->>SDK: Valid JSON Chunk
        SDK-->>UI: MessageResponse.chunk(text)
    end
    UI->>UI: JSONDecoder().decode(SloganResponse.self, from: jsonData)
```

**Key Call Sites:**
- Setting response format: `options.jsonSchemaConstraint = SloganResponse.jsonSchema()` [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift:123]()
- Streaming the JSON: `constrainedConversation.generateResponse(message: userMessage, generationOptions: options)` [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift:131-132]()
- Decoding: `JSONDecoder().decode(SloganResponse.self, from: jsonData)` [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift:154]()

### Recipe Generator Implementation (JSON Fallback)
In some cases, developers may choose to prompt the model for JSON without SDK-level constraints, manually parsing the resulting string. This is demonstrated in the `RecipeGenerator` example where the `GeneratorViewModel` searches for JSON delimiters `{` and `}` within the `fullText` before decoding [iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift:95-100]().

**Sources:** [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift:121-154](), [iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift:74-107]()

---

## Error Handling and Fallback Pattern

While constrained generation significantly improves reliability, developers should implement a fallback pattern to handle parsing errors or model limitations.

In the `SloganStore`, if the constrained generation fails (e.g., during JSON decoding), the system catches the error and restarts the request using a standard `Conversation` without specific `GenerationOptions` [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift:172-187](). This ensures the user still receives an answer, even if it isn't perfectly structured.

### Fallback Logic Flow
1. **Attempt** constrained generation with `GenerationOptions.jsonSchemaConstraint` [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift:123]().
2. **Collect** all `MessageResponse.chunk` events into a response string [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift:135-150]().
3. **Try** to decode the string into the target object [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift:154]().
4. **Catch** failure: Print error and re-run `generateResponse` using a regular `Conversation` [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift:174-187]().

**Sources:** [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift:172-205]()

---

## Summary Table: Implementation Comparison

| Feature | iOS (Macro-based) | iOS (Manual/Protocol) | iOS (Manual String Parsing) |
| :--- | :--- | :--- | :--- |
| **Definition** | `@Generatable` struct | `GeneratableType` protocol | Standard `Codable` struct |
| **Field Info** | `@Guide("description")` | `jsonSchema()` method | Prompt instructions |
| **Options Set** | `jsonSchemaConstraint` | `jsonSchemaConstraint` | N/A (Standard prompt) |
| **Parsing** | `JSONDecoder` | `JSONDecoder` | `JSONDecoder` with string slicing |

**Sources:** [iOS/LeapSloganExample/LeapSloganExample/SloganGeneratable.swift:5-25](), [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift:122-154](), [iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift:94-107]()

---

# Page: Android Examples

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

# Page: Android Architecture: MVI Pattern

# Android Architecture: MVI Pattern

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
- [Android/LeapChat/app/build.gradle.kts](Android/LeapChat/app/build.gradle.kts)
- [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt](Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt)
- [Android/LeapChat/settings.gradle.kts](Android/LeapChat/settings.gradle.kts)
- [Android/ShareAI/app/build.gradle.kts](Android/ShareAI/app/build.gradle.kts)
- [Android/ShareAI/app/src/main/java/com/leap/shareai/screens/SummaryAppScreenUI.kt](Android/ShareAI/app/src/main/java/com/leap/shareai/screens/SummaryAppScreenUI.kt)
- [Android/ShareAI/settings.gradle.kts](Android/ShareAI/settings.gradle.kts)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page describes the mandatory **Model-View-Intent (MVI)** architecture used across all Android examples in this repository. This pattern ensures a unidirectional data flow, making the state of the application predictable, testable, and easy to debug when interacting with asynchronous AI model inference [Android/LeapAudioDemo/README.md:79-81]().

## Architectural Overview

The MVI implementation in the LeapSDK examples consists of four primary components:
1.  **State**: A single immutable data class representing the entire UI state.
2.  **Event (Intent)**: A sealed interface representing user actions or system events.
3.  **ViewModel**: The state holder that processes events and updates the state.
4.  **View (Composable)**: Stateless UI components that render the state and emit events.

### Data Flow Diagram

The following diagram illustrates the unidirectional flow from user interaction to state update.

**MVI Unidirectional Flow**
```mermaid
graph LR
    subgraph "View Layer"
        "UI"["Stateless Composable"]
    end

    subgraph "Logic Layer"
        "VM"["ViewModel"]
        "State"["StateFlow (Immutable State)"]
    end

    subgraph "External"
        "SDK"["LeapSDK / Hardware"]
    end

    "UI" -- "Emits AudioDemoEvent" --> "VM"
    "VM" -- "Calls SDK/Audio APIs" --> "SDK"
    "SDK" -- "Flow/Callbacks" --> "VM"
    "VM" -- "State.update { ... }" --> "State"
    "State" -- "Triggers Recomposition" --> "UI"
```
Sources: [AGENTS.md:114-115](), [Android/LeapAudioDemo/README.md:81-93]()

## Key Components

### 1. State Data Classes
State is defined as a single `data class`. This ensures that the UI always has a consistent snapshot of the application. Using `copy()` allows for partial updates while maintaining immutability [AGENTS.md:117-124]().

In the `LeapAudioDemo`, the state tracks model loading, recording status, and the list of messages:
*   `modelState`: Tracks if the model is `Loading`, `Ready`, or `Error`.
*   `recordingState`: Tracks `Idle` vs `Recording`.
*   `messages`: A list of `ChatMessage` objects for the UI to display.

Sources: [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:47-48](), [AGENTS.md:119-124]()

### 2. Sealed Event Interfaces
User intentions are captured as `sealed interface` types. This provides exhaustive `when` checks in the ViewModel, ensuring every possible user action is handled [AGENTS.md:126-131]().

| Event Type | Purpose | Entity in Code |
| :--- | :--- | :--- |
| **Model Control** | Triggering downloads or loading | `AudioDemoEvent.LoadModel` |
| **User Input** | Updating text or sending audio | `AudioDemoEvent.SendTextPrompt` |
| **Hardware Control** | Managing mic or speakers | `AudioDemoEvent.StartRecording` |
| **Lifecycle** | Cancelling ongoing generation | `AudioDemoEvent.StopGeneration` |

Sources: [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:128-145](), [AGENTS.md:128-131]()

### 3. ViewModel Implementation
The ViewModel maintains a `MutableStateFlow` for internal updates and exposes a read-only `StateFlow` to the UI [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:47-48](). 

**Key Responsibilities:**
*   **Event Handling**: The `onEvent(event: AudioDemoEvent)` function is the sole entry point for UI interactions [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:128]().
*   **State Updates**: Uses `.update { it.copy(...) }` to ensure thread-safe atomic updates to the state [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:25]().
*   **Side Effects**: One-time events (like showing a Snackbar) are handled via `SharedFlow` to prevent re-triggering on configuration changes [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:51-57]().

Sources: [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:47-57](), [AGENTS.md:134-152]()

### 4. Stateless Composables
Composables in these examples are "pure" functions. They do not hold internal state or reference the ViewModel directly. Instead, they receive the current `State` and an `onEvent` lambda [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoScreen.kt:93]().

**Benefits:**
*   **Testability**: UI can be tested in isolation by passing mock states.
*   **Previewability**: Easy to create Compose Previews for different states (e.g., `Loading`, `Error`).

Sources: [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoScreen.kt:93](), [AGENTS.md:154-163]()

## Concurrency and Threading Strategy

The MVI pattern is supported by a robust Kotlin Coroutines strategy to handle long-running AI inference without blocking the UI [AGENTS.md:173-175]().

### Dispatcher Usage
| Dispatcher | Use Case |
| :--- | :--- |
| `Dispatchers.Main` | Default for `viewModelScope`; used for UI state updates [AGENTS.md:179](). |
| `Dispatchers.IO` | Used for `LeapModelDownloader` operations, File I/O, and `AudioTrack` streaming [AGENTS.md:177](), [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt:45](). |
| `Dispatchers.Default` | Used for CPU-intensive tasks like processing raw audio samples [AGENTS.md:178](). |

### Side Effect Handling
For transient events that should not be part of the persistent state (e.g., navigation, alerts), a `MutableSharedFlow` is used with `extraBufferCapacity = 1` to ensure events are not lost if the UI is temporarily unavailable [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:51-56]().

**Code to Entity Space: Side Effect Pipeline**
```mermaid
sequenceDiagram
    participant VM as "AudioDemoViewModel"
    participant SF as "SharedFlow (sideEffect)"
    participant UI as "MainActivity / AudioDemoApp"

    VM->>SF: emit(AudioDemoSideEffect.ShowSnackbar("Error"))
    SF-->>UI: viewModel.sideEffect.collect { sideEffect -> ... }
    Note over UI: Shows Snackbar via snackbarHostState.showSnackbar()
```
Sources: [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:51-57](), [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/MainActivity.kt:73-84]()

## Implementation Example: Audio Recording
This diagram bridges the natural language "Start Recording" to the specific code entities involved in the MVI flow.

**Code Entity Mapping: Recording Flow**
```mermaid
graph TD
    subgraph "View (AudioDemoScreen.kt)"
        "FAB"["FloatingActionButton"]
    end

    subgraph "ViewModel (AudioDemoViewModel.kt)"
        "onEvent"["onEvent(AudioDemoEvent.StartRecording)"]
        "startRec"["startRecording()"]
        "stateUpdate"["_state.update { it.copy(recordingState = RecordingState.Recording) }"]
    end

    subgraph "Service (AudioRecorder.kt)"
        "AR"["AudioRecorder.start()"]
    end

    "FAB" -- "onClick" --> "onEvent"
    "onEvent" --> "startRec"
    "startRec" --> "AR"
    "startRec" --> "stateUpdate"
```
Sources: [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoScreen.kt:163-164](), [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:138](), [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt:46]()

---

# Page: LeapChat — Android Chat Example

# LeapChat — Android Chat Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/android-leap-chat-test.yml](.github/workflows/android-leap-chat-test.yml)
- [Android/LeapChat/README.md](Android/LeapChat/README.md)
- [Android/LeapChat/app/build.gradle.kts](Android/LeapChat/app/build.gradle.kts)
- [Android/LeapChat/app/src/androidTest/java/ai/liquid/leapchat/MainActivityTest.kt](Android/LeapChat/app/src/androidTest/java/ai/liquid/leapchat/MainActivityTest.kt)
- [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt](Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt)
- [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/views/AssistantMessage.kt](Android/LeapChat/app/src/main/java/ai/liquid/leapchat/views/AssistantMessage.kt)
- [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/views/ChatHistory.kt](Android/LeapChat/app/src/main/java/ai/liquid/leapchat/views/ChatHistory.kt)
- [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/views/ToolMessage.kt](Android/LeapChat/app/src/main/java/ai/liquid/leapchat/views/ToolMessage.kt)
- [Android/LeapChat/app/src/main/res/drawable/plugin_outline.xml](Android/LeapChat/app/src/main/res/drawable/plugin_outline.xml)
- [Android/LeapChat/app/src/main/res/values/strings.xml](Android/LeapChat/app/src/main/res/values/strings.xml)
- [Android/LeapChat/settings.gradle.kts](Android/LeapChat/settings.gradle.kts)
- [Android/ShareAI/app/build.gradle.kts](Android/ShareAI/app/build.gradle.kts)
- [Android/ShareAI/app/src/main/java/com/leap/shareai/screens/SummaryAppScreenUI.kt](Android/ShareAI/app/src/main/java/com/leap/shareai/screens/SummaryAppScreenUI.kt)
- [Android/ShareAI/settings.gradle.kts](Android/ShareAI/settings.gradle.kts)

</details>



LeapChat is a full-featured Android demonstration of the LeapSDK, showcasing a conversational AI interface built with Jetpack Compose. It serves as a reference implementation for managing model lifecycles, streaming multi-part responses (including reasoning and tool calls), and persisting conversation state across Android Activity lifecycles.

## Architecture and Data Flow

LeapChat follows a reactive pattern where the `MainActivity` manages the `ModelRunner` and `Conversation` instances, while the UI reacts to changes in `MutableLiveData` holders.

### System Interaction Diagram
The following diagram illustrates how user input travels through the LeapSDK to produce streaming updates in the UI.

**LeapChat Inference Flow**
```mermaid
graph TD
    subgraph "UI_Layer_(Jetpack_Compose)"
        Input["TextField_(userInputFieldText)"]
        History["ChatHistory_View"]
    end

    subgraph "Logic_Layer_(MainActivity)"
        VM_State["chatMessageHistory_(MutableLiveData)"]
        Send["send()_Function"]
        Conv["ai.liquid.leap.Conversation"]
    end

    subgraph "SDK_Layer_(LeapSDK)"
        Runner["ai.liquid.leap.ModelRunner"]
        Gen["generateResponse()_Flow"]
    end

    Input -->|"onClick_Send"| Send
    Send -->|"addMessage"| Conv
    Send -->|"generateResponse"| Runner
    Runner -->|"MessageResponse.Chunk"| Gen
    Runner -->|"MessageResponse.ReasoningChunk"| Gen
    Gen -->|"update_state"| VM_State
    VM_State -->|"recompose"| History
```
**Sources:** [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt:71-105](), [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt:132-180]()

## Conversation History and Serialization

LeapChat utilizes `kotlinx.serialization` to handle the persistence of chat history. This is critical for maintaining context when the Android system destroys and recreates the `MainActivity` (e.g., during screen rotation).

### Key Implementation Details
*   **Data Model**: The app uses `ChatMessageDisplayItem` to bridge SDK-level `ChatMessage` objects with UI-friendly fields like `reasoning`.
*   **Serialization**: The conversation state is managed through JSON serialization using `kotlinx.serialization.json.Json` [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt:59-60](), [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt:105-105]().
*   **Lifecycle Persistence**: The `onSaveInstanceState` bundle stores the `conversationHistoryJSONString` [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt:121-126](), which is reloaded in `onCreate` via `loadState` [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt:107-114]().

**Sources:** [Android/LeapChat/README.md:1-12](), [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt:88-94](), [Android/LeapChat/app/build.gradle.kts:7-7]()

## Tool Calling (Function Calling)

The example demonstrates how to integrate function calling (tools) to extend model capabilities, such as performing accurate mathematical computations.

### Tool Definition and Execution
1.  **LeapFunction**: Tools are defined using SDK primitives like `LeapFunction` and `LeapFunctionParameter` [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt:10-13]().
2.  **Toggle Logic**: Users can enable or disable tool usage via a UI button that modifies the `isToolEnabled` state [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt:101-103](), [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt:168-175]().
3.  **UI Feedback**: String resources `tool_on_button_label` and `tool_off_button_label` provide user feedback on the tool status [Android/LeapChat/app/src/main/res/values/strings.xml:9-10]().
4.  **Tool Execution**: When the SDK returns a `LeapFunctionCall`, the app processes the request and appends a `ChatMessage.Role.TOOL` message back to the history [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/views/ChatHistory.kt:39-41]().

**Sources:** [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt:10-13](), [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt:168-175]()

## UI Components

The UI is built with stateless Composables that handle different message types through a centralized history view.

### Chat Components Hierarchy
```mermaid
graph TD
    Main["MainActivity_(Scaffold)"]
    History["ChatHistory_(LazyColumn)"]
    Input["Input_Bar_(Row)"]
    
    History -->|"items()"| Msg{"Role_Dispatcher"}
    Msg -->|"USER"| UM["UserMessage"]
    Msg -->|"ASSISTANT"| AM["AssistantMessage"]
    Msg -->|"TOOL"| TM["ToolMessage"]

    AM -->|"displays"| Reasoning["Reasoning_Text_(bodySmall)"]
    AM -->|"displays"| Content["Content_Text_(bodyMedium)"]
```
**Sources:** [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/views/ChatHistory.kt:19-51](), [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/views/AssistantMessage.kt:26-50]()

### Component Details
| Component | Responsibility | Key Features |
| :--- | :--- | :--- |
| `ChatHistory` | Manages the scrollable list of messages. | Uses `rememberLazyListState` to auto-scroll to the bottom when the history updates [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/views/ChatHistory.kt:23-27](). |
| `AssistantMessage` | Renders AI responses. | Specifically handles `reasoningText` display (bodySmall) separately from the main response (bodyMedium) [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/views/AssistantMessage.kt:28-48](). |
| `ToolMessage` | Renders function call results. | Uses the `plugin_outline` icon to distinguish tool output from assistant text [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/views/ToolMessage.kt:28-35](), [Android/LeapChat/app/src/main/res/drawable/plugin_outline.xml:1-6](). |

## Model Management

LeapChat handles the heavy lifting of model acquisition and memory management:
*   **Downloading**: Uses `LeapModelDownloader` with a notification configuration to fetch models from the library [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt:8-9]().
*   **Loading**: The `loadModel` function initializes the `ModelRunner` and handles status updates [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt:151-152]().
*   **Cleanup**: To prevent memory leaks or ANR (App Not Responding) during shutdown, the `modelRunner` is explicitly unloaded in `onDestroy` within a `lifecycleScope` [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt:116-119]().

**Sources:** [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt:75-82](), [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/MainActivity.kt:150-153]()

## Testing

The project includes Instrumentation tests (`androidTest`) that perform end-to-end chat validation on a device or emulator.

*   **E2E Test**: `MainActivityE2EAssetTests` automates the process of waiting for model loading (using a 5-minute timeout), entering a prompt (e.g., "How many 'r' are there in 'strawberry'?"), and asserting that the `AssistantMessageViewText` contains the expected response [Android/LeapChat/app/src/androidTest/java/ai/liquid/leapchat/MainActivityTest.kt:27-64]().
*   **CI Integration**: The build and tests are automated via GitHub Actions using Firebase Test Lab, targeting a `MediumPhone.arm` device running Android version 36 [.github/workflows/android-leap-chat-test.yml:52-57]().

**Sources:** [Android/LeapChat/app/src/androidTest/java/ai/liquid/leapchat/MainActivityTest.kt:18-64](), [.github/workflows/android-leap-chat-test.yml:38-57]()

---

# Page: LeapAudioDemo — Android Audio Example

# LeapAudioDemo — Android Audio Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AndroidStringProvider.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AndroidStringProvider.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoScreen.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoScreen.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioEncoder.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioEncoder.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayback.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayback.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecording.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecording.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/MainActivity.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/MainActivity.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/StringProvider.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/StringProvider.kt)
- [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioEncoderTest.kt](Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioEncoderTest.kt)
- [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioPlayback.kt](Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioPlayback.kt)
- [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioRecording.kt](Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioRecording.kt)
- [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/TestStringProvider.kt](Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/TestStringProvider.kt)

</details>



The **LeapAudioDemo** is a specialized Android application demonstrating real-time, multimodal audio interaction using the LeapSDK. It showcases full-duplex capabilities: capturing user speech via the microphone, processing it through an audio-capable Large Language Model (LLM), and streaming interleaved text and audio responses back to the user with low latency.

## Architecture Overview

The application follows the **MVI (Model-View-Intent)** pattern, consistent with other Android examples in the repository. It leverages Jetpack Compose for the UI and Kotlin Coroutines/Flow for managing the complex asynchronous lifecycle of audio recording, model inference, and playback.

### System Components Diagram

The following diagram illustrates the relationship between the UI, the ViewModel, and the specialized audio hardware abstractions.

**Audio Demo Component Map**
```mermaid
graph TD
    subgraph "View Layer (Compose)"
        ADS["AudioDemoScreen"]
        ADA["AudioDemoApp"]
    end

    subgraph "ViewModel Layer (State Management)"
        ADVM["AudioDemoViewModel"]
        ADS_ST["AudioDemoState"]
        ADSE["AudioDemoSideEffect"]
    end

    subgraph "Audio Hardware Abstraction"
        AR["AudioRecorder"]
        AP["AudioPlayer"]
        AREC_INT["AudioRecording (Interface)"]
        APLAY_INT["AudioPlayback (Interface)"]
    end

    subgraph "LeapSDK Core"
        MR["ModelRunner"]
        CONV["Conversation"]
        LMD["LeapModelDownloader"]
    end

    ADA --> ADVM
    ADVM --> ADS_ST
    ADVM --> ADSE
    ADS_ST --> ADS
    ADS -- "AudioDemoEvent" --> ADVM
    
    ADVM --> AREC_INT
    ADVM --> APLAY_INT
    AREC_INT -.-> AR
    APLAY_INT -.-> AP
    
    ADVM --> MR
    ADVM --> CONV
    ADVM --> LMD
```
**Sources:** `[Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:29-93]()`, `[Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoScreen.kt:93-149]()`, `[Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/MainActivity.kt:39-124]()`

---

## Audio Recording Subsystem

The `AudioRecorder` class manages the device microphone using the Android `AudioRecord` API. It is configured for high-fidelity capture optimized for the LeapSDK audio models.

### Implementation Details
- **Format:** 16 kHz mono PCM float (`ENCODING_PCM_FLOAT`). [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt:31-33]()
- **Safety Limits:** A hard limit of 60 seconds (`MAX_RECORDING_SECONDS`) is enforced to prevent Out-of-Memory (OOM) errors during long captures. [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt:34-35]()
- **Concurrency:** Recording occurs in a background coroutine using `Dispatchers.IO`. [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt:91-132]()
- **Thread Safety:** Access to the `recordedSamples` list is protected by a `Mutex`. [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt:97-109]()

### Recording Data Flow
```mermaid
sequenceDiagram
    participant VM as "AudioDemoViewModel"
    participant AR as "AudioRecorder"
    participant HW as "Android AudioRecord"

    VM->>AR: "start()"
    AR->>HW: "startRecording()"
    loop Every buffer period
        HW-->>AR: "read(FloatArray)"
        AR->>AR: "Append to recordedSamples"
    end
    VM->>AR: "stop()"
    AR->>HW: "stop() & release()"
    AR-->>VM: "AudioCapture(samples, sampleRate)"
```
**Sources:** `[Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt:46-170]()`, `[Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecording.kt:9-40]()`

---

## Audio Playback Subsystem

The `AudioPlayer` handles the output of AI-generated speech using `AudioTrack`. It supports two distinct modes:
1.  **Static Playback:** Plays a complete buffer of audio (used for replaying previous messages) via `play()`. [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt:257-300]()
2.  **Streaming Playback:** Plays audio chunks as they are generated by the model, minimizing "Time to First Audio" (TTFA) using `startStreaming()` and `writeStream()`. [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt:126-218]()

### Backpressure and Buffering
To handle scenarios where the model generates audio faster than the hardware can play it, the `AudioPlayer` uses a Kotlin `Channel` with a capacity of 200 chunks (`AUDIO_QUEUE_CAPACITY`). [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt:55-56]()
- If the channel is full, `writeStream` returns `false`, signaling backpressure. [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt:229-231]()
- The `AudioTrack` uses an 8x multiplier on the minimum buffer size to prevent underruns and glitches. [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt:175]()

### Audio Focus Management
The player implements `AudioManager.OnAudioFocusChangeListener` to handle system events like incoming phone calls or notifications.
- **AUDIOFOCUS_LOSS:** Immediately stops playback and abandons focus. [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt:73-78]()
- **Transient Loss:** Stops playback but retains focus to avoid confusing the user with mid-sentence resumption. [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt:79-84]()

**Sources:** `[Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt:34-108]()`, `[Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayback.kt:9-82]()`

---

## MVVM and State Management

The `AudioDemoViewModel` orchestrates the interaction between the SDK and the audio hardware.

### Key State Properties
The `AudioDemoState` data class tracks the following entities:
- `messages`: List of `AudioDemoMessage` containing text and optional audio data. [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:47]()
- `modelState`: Enum tracking the `ModelState` lifecycle (`NotLoaded`, `Loading`, `Ready`, `Error`). [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:149-155]()
- `recordingState`: Tracks `RecordingState` (`Idle` vs `Recording` with duration). [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:91]()
- `playingMessageId`: The ID of the message currently being played by the `AudioPlayer`. [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:72-76]()

### Response Handling Flow
When a response is generated via `generateResponse`, the ViewModel processes `MessageResponse` variants:
1.  **Chunk:** Appends text to the current assistant message in the UI. [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:9]()
2.  **AudioSample:** Forwards the raw PCM samples immediately to `audioPlayer.writeStream()`. [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:9]()
3.  **Complete:** Finalizes the message and stops the audio stream via `audioPlayer.finishStreaming()`. [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayback.kt:39]()

**Sources:** `[Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:47-57]()`, `[Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:128-145]()`

---

## UI Components

The `AudioDemoScreen` provides a chat-like interface with specific enhancements for audio interaction.

- **Recording FAB:** A `FloatingActionButton` that toggles recording. It includes a 500ms debounce (`fabClickDebounceMs`) to prevent accidental double-taps. [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoScreen.kt:133-139]()
- **Message Bubbles:** Display text and a "Play/Stop" button (`Icons.filled.PlayArrow`, `Icons.filled.Stop`) for messages containing audio data. [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoScreen.kt:28-32]()
- **Accessibility:** Uses `AccessibilityManager.announceForAccessibility` to announce recording state changes (e.g., `status_recording`) for visually impaired users. [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoScreen.kt:82-89]() [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoScreen.kt:105-121]()

### Permissions Handling
The `MainActivity` manages `Manifest.permission.RECORD_AUDIO` and `Manifest.permission.POST_NOTIFICATIONS` (for model download progress). It requests these via `permissionLauncher` only when the user attempts to load the model. [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/MainActivity.kt:51-70]() [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/MainActivity.kt:99-109]()

**Sources:** `[Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoScreen.kt:93-149]()`, `[Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/MainActivity.kt:39-124]()`

---

## Testing Strategy

The demo includes a comprehensive test suite using **Robolectric** and the **Fake** pattern to avoid brittle mocks.

- **FakeAudioPlayback:** Implements `AudioPlayback` to track call counts like `playCallCount` and simulate callbacks like `simulatePlaybackCompleted()` without requiring hardware. [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioPlayback.kt:27-32]() [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioPlayback.kt:136-139]()
- **FakeAudioRecording:** Allows tests to control recording behavior via `startShouldSucceed` and `captureToReturn` without microphone access. [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioRecording.kt:9-26]()
- **TestStringProvider:** A simple implementation of `StringProvider` that allows setting test strings for resource IDs without an Android `Context`. [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/TestStringProvider.kt:16-37]()
- **AudioEncoder:** A utility used to convert float samples to WAV format for persistence or export. [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioEncoder.kt:12-23]()

**Sources:** `[Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioPlayback.kt:1-204]()`, `[Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioRecording.kt:1-56]()`, `[Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioEncoder.kt:1-53]()`

---

# Page: Additional Android Examples

# Additional Android Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/LeapAudioDemo/settings.gradle.kts](Android/LeapAudioDemo/settings.gradle.kts)
- [Android/LeapKoogAgent/settings.gradle.kts](Android/LeapKoogAgent/settings.gradle.kts)
- [Android/RecipeGenerator/app/build.gradle.kts](Android/RecipeGenerator/app/build.gradle.kts)
- [Android/RecipeGenerator/app/src/main/AndroidManifest.xml](Android/RecipeGenerator/app/src/main/AndroidManifest.xml)
- [Android/RecipeGenerator/app/src/main/java/ai/liquid/recipegenerator/MainActivity.kt](Android/RecipeGenerator/app/src/main/java/ai/liquid/recipegenerator/MainActivity.kt)
- [Android/RecipeGenerator/app/src/main/java/ai/liquid/recipegenerator/MainActivityViewModel.kt](Android/RecipeGenerator/app/src/main/java/ai/liquid/recipegenerator/MainActivityViewModel.kt)
- [Android/RecipeGenerator/settings.gradle.kts](Android/RecipeGenerator/settings.gradle.kts)
- [Android/ShareAI/.gitignore](Android/ShareAI/.gitignore)
- [Android/ShareAI/README.md](Android/ShareAI/README.md)
- [Android/ShareAI/app/.gitignore](Android/ShareAI/app/.gitignore)
- [Android/ShareAI/app/proguard-rules.pro](Android/ShareAI/app/proguard-rules.pro)
- [Android/ShareAI/app/src/main/AndroidManifest.xml](Android/ShareAI/app/src/main/AndroidManifest.xml)
- [Android/ShareAI/app/src/main/java/com/leap/shareai/MainActivity.kt](Android/ShareAI/app/src/main/java/com/leap/shareai/MainActivity.kt)
- [Android/ShareAI/app/src/main/java/com/leap/shareai/model/ChatMessageDisplayItem.kt](Android/ShareAI/app/src/main/java/com/leap/shareai/model/ChatMessageDisplayItem.kt)
- [Android/ShareAI/app/src/main/java/com/leap/shareai/ui/theme/Color.kt](Android/ShareAI/app/src/main/java/com/leap/shareai/ui/theme/Color.kt)
- [Android/ShareAI/app/src/main/java/com/leap/shareai/viewmodels/AIChatViewModel.kt](Android/ShareAI/app/src/main/java/com/leap/shareai/viewmodels/AIChatViewModel.kt)
- [Android/SloganApp/app/build.gradle.kts](Android/SloganApp/app/build.gradle.kts)
- [Android/SloganApp/app/src/main/java/ai/liquid/sloganapp/MainActivity.kt](Android/SloganApp/app/src/main/java/ai/liquid/sloganapp/MainActivity.kt)
- [Android/SloganApp/app/src/main/res/values/strings.xml](Android/SloganApp/app/src/main/res/values/strings.xml)
- [Android/SloganApp/gradle/wrapper/gradle-wrapper.properties](Android/SloganApp/gradle/wrapper/gradle-wrapper.properties)
- [Android/SloganApp/settings.gradle.kts](Android/SloganApp/settings.gradle.kts)
- [Android/VLMExample/app/build.gradle.kts](Android/VLMExample/app/build.gradle.kts)
- [Android/VLMExample/app/src/main/java/ai/liquid/vlmtestapp/MainActivity.kt](Android/VLMExample/app/src/main/java/ai/liquid/vlmtestapp/MainActivity.kt)
- [Android/VLMExample/settings.gradle.kts](Android/VLMExample/settings.gradle.kts)

</details>



This page documents the remaining Android example applications in the LeapSDK repository. These apps demonstrate specialized use cases including traditional View-based layouts, structured JSON generation, vision-language processing, and system-level integration via Android Intents.

## SloganApp: Traditional View Layout

The `SloganApp` demonstrates how to integrate LeapSDK into an Android application using traditional XML layouts and `ComponentActivity` instead of the modern Jetpack Compose MVI pattern used in other examples [Android/SloganApp/app/src/main/java/ai/liquid/sloganapp/MainActivity.kt:35-46](). It serves as a reference for legacy project integration.

### Implementation Details
- **Model Management**: It uses `LeapModelDownloader` to fetch the `Qwen3-0.6B` model with `Q8_0` quantization [Android/SloganApp/app/src/main/java/ai/liquid/sloganapp/MainActivity.kt:63-64]().
- **Progress Tracking**: The app implements a manual progress observer using `downloaderInstance.observeDownloadProgress` to update a `TextView` with percentage and MB stats [Android/SloganApp/app/src/main/java/ai/liquid/sloganapp/MainActivity.kt:86-113]().
- **Inference**: It uses a `SYSTEM_PROMPT` to define the "marketing expert" persona and a `USER_PROMPT_TEMPLATE` with the `/no_think` prefix to optimize for direct slogan generation [Android/SloganApp/app/src/main/java/ai/liquid/sloganapp/MainActivity.kt:30-32]().
- **Streaming UI**: Response chunks are appended to a `TextView` inside a `ScrollView`, which is programmatically scrolled to the bottom on each update [Android/SloganApp/app/src/main/java/ai/liquid/sloganapp/MainActivity.kt:150-163]().

### SloganApp Component Interaction
Title: SloganApp View-to-SDK Flow
```mermaid
graph TD
    subgraph "View Space"
        btn["Button (Generate)"]
        txt["TextView (Output)"]
        status["TextView (Model Status)"]
    end

    subgraph "Code Entity Space"
        MA["MainActivity"]
        LMD["LeapModelDownloader"]
        MR["ModelRunner"]
        CV["Conversation"]
    end

    btn -->|"onClick"| MA
    MA -->|"queryStatus/requestDownload"| LMD
    LMD -->|"loadModel"| MR
    MR -->|"createConversation"| CV
    CV -->|"generateResponse"| MA
    MA -->|"setText/append"| txt
    MA -->|"setTextColor"| status
```
Sources: [Android/SloganApp/app/src/main/java/ai/liquid/sloganapp/MainActivity.kt:41-163]()

---

## RecipeGenerator: Structured Output

The `RecipeGenerator` focuses on **Constrained Generation**, ensuring the model outputs valid JSON that conforms to a specific schema defined by Kotlin data classes.

### Key Features
- **@Generatable**: Uses the LeapSDK annotation on the `Recipe` data class to define the data structure. This allows the SDK to automatically handle JSON schema enforcement [Android/RecipeGenerator/app/src/main/java/ai/liquid/recipegenerator/MainActivityViewModel.kt:32-48]().
- **@Guide**: Provides natural language hints to the LLM for specific fields, such as "Cooking time in minutes" for the `cookingTime` integer [Android/RecipeGenerator/app/src/main/java/ai/liquid/recipegenerator/MainActivityViewModel.kt:39-40]().
- **Model**: Specifically uses the `LFM2-700M` model with `Q8_0` quantization [Android/RecipeGenerator/app/src/main/java/ai/liquid/recipegenerator/MainActivityViewModel.kt:55-56]().
- **Automatic Schema Injection**: By calling `options.setResponseFormatType<Recipe>()`, the SDK injects the required JSON schema into the model's generation constraints [Android/RecipeGenerator/app/src/main/java/ai/liquid/recipegenerator/MainActivityViewModel.kt:135-136]().
- **Safe Unloading**: The `onCleared()` method ensures the model is unloaded on an IO dispatcher to prevent Application Not Responding (ANR) errors on the main thread [Android/RecipeGenerator/app/src/main/java/ai/liquid/recipegenerator/MainActivityViewModel.kt:169-181]().

Sources: [Android/RecipeGenerator/app/src/main/java/ai/liquid/recipegenerator/MainActivityViewModel.kt:31-182]()

---

## VLMExample: Vision-Language Model

The `VLMExample` demonstrates the Vision-Language Model (VLM) capabilities, allowing the app to describe images captured by the device camera.

### Technical Stack
- **Model**: Uses the `LFM2.5-VL-1.6B` model, which supports multimodal inputs [Android/VLMExample/app/src/main/java/ai/liquid/vlmtestapp/MainActivity.kt:119]().
- **Image Rendering**: Uses the **Coil** library (`coil-compose`) for rendering the captured image via `AsyncImage` [Android/VLMExample/app/src/main/java/ai/liquid/vlmtestapp/MainActivity.kt:102-106](), [Android/VLMExample/app/build.gradle.kts:67]().
- **Camera Integration**: Utilizes `ActivityResultContracts.TakePicture()` to capture photos and store them in the external cache directory [Android/VLMExample/app/src/main/java/ai/liquid/vlmtestapp/MainActivity.kt:52-68]().
- **Multimodal Inference**: The captured `ByteArray` is passed to the model. While the snippet shows the setup, standard VLM usage involves `ChatMessageContent.Image` to wrap the raw bytes for the `Conversation` [Android/VLMExample/app/src/main/java/ai/liquid/vlmtestapp/MainActivity.kt:117-155]().

Sources: [Android/VLMExample/app/src/main/java/ai/liquid/vlmtestapp/MainActivity.kt:40-155](), [Android/VLMExample/app/build.gradle.kts:46-67]()

---

## ShareAI: System Integration

`ShareAI` is a utility application that acts as a web page summarizer. It leverages the Android **Share Intent** to receive URLs from other apps and process them locally using a lightweight LLM.

### Implementation Highlights
- **Model**: Uses the compact `LFM2-350M` model, ideal for fast text summarization on mobile devices [Android/ShareAI/app/src/main/java/com/leap/shareai/viewmodels/AIChatViewModel.kt:39]().
- **Summarization Logic**: Uses a specific system prompt: "Make a summary less than 500 words of the following text. Use Markdown If needed" [Android/ShareAI/app/src/main/java/com/leap/shareai/viewmodels/AIChatViewModel.kt:41]().
- **State Management**: The `AIChatViewModel` tracks `responseChunks` and `reasoningChunks` via `MutableSharedFlow` to provide a streaming UI experience [Android/ShareAI/app/src/main/java/com/leap/shareai/viewmodels/AIChatViewModel.kt:52-56]().
- **Download Notifications**: Configures `LeapModelDownloaderNotificationConfig` to show custom titles in the Android notification tray during the model download [Android/ShareAI/app/src/main/java/com/leap/shareai/viewmodels/AIChatViewModel.kt:77-80]().

### ShareAI Data Pipeline
Title: ShareAI ViewModel Inference Pipeline
```mermaid
graph TD
    subgraph "Input Source"
        UI["UI (User Input/URL)"]
    end

    subgraph "AIChatViewModel Entities"
        VM["AIChatViewModel"]
        LMD["LeapModelDownloader"]
        MR["ModelRunner"]
        CV["Conversation"]
    end

    subgraph "Output Streams"
        RC["responseChunks (SharedFlow)"]
        RE["reasoningChunks (SharedFlow)"]
    end

    UI -->|"sendMessage(input)"| VM
    VM -->|"loadModel"| LMD
    LMD -->|"load"| MR
    MR -->|"createConversation"| CV
    CV -->|"generateResponse"| VM
    VM -->|"emit"| RC
    VM -->|"emit"| RE
```
Sources: [Android/ShareAI/app/src/main/java/com/leap/shareai/viewmodels/AIChatViewModel.kt:35-166]()

---

## Dependencies and Requirements

All additional examples share a common baseline for Android development:
- **Min SDK**: 31 [Android/SloganApp/app/build.gradle.kts:15](), [Android/RecipeGenerator/app/build.gradle.kts:16]().
- **Compile/Target SDK**: 36 [Android/SloganApp/app/build.gradle.kts:11-17](), [Android/RecipeGenerator/app/build.gradle.kts:12-17]().
- **Java Version**: JVM 11 [Android/SloganApp/app/build.gradle.kts:33-39](), [Android/RecipeGenerator/app/build.gradle.kts:33-40]().
- **Core SDKs**: Every project includes `libs.leap.sdk` and `libs.leap.model.downloader` [Android/RecipeGenerator/app/build.gradle.kts:57-58](), [Android/SloganApp/app/build.gradle.kts:56-57]().

Sources: [Android/SloganApp/app/build.gradle.kts:1-66](), [Android/RecipeGenerator/app/build.gradle.kts:1-67](), [Android/VLMExample/app/build.gradle.kts:1-67]()

---

# Page: LeapKoogAgent — AI Agent with Koog Framework

# LeapKoogAgent — AI Agent with Koog Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/LeapKoogAgent/README.md](Android/LeapKoogAgent/README.md)
- [Android/LeapKoogAgent/app/build.gradle.kts](Android/LeapKoogAgent/app/build.gradle.kts)
- [Android/LeapKoogAgent/app/src/main/AndroidManifest.xml](Android/LeapKoogAgent/app/src/main/AndroidManifest.xml)
- [Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/App.kt](Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/App.kt)
- [Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/MainActivity.kt](Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/MainActivity.kt)
- [Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/agents/calculator/CalculatorAgentProvider.kt](Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/agents/calculator/CalculatorAgentProvider.kt)
- [Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/agents/calculator/CalculatorTools.kt](Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/agents/calculator/CalculatorTools.kt)
- [Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/agents/common/AgentProvider.kt](Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/agents/common/AgentProvider.kt)
- [Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/agents/common/Common.kt](Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/agents/common/Common.kt)
- [Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/agents/common/ExitTool.kt](Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/agents/common/ExitTool.kt)
- [Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/agents/weather/OpenMeteoClient.kt](Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/agents/weather/OpenMeteoClient.kt)
- [Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/agents/weather/WeatherAgentProvider.kt](Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/agents/weather/WeatherAgentProvider.kt)
- [Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/agents/weather/WeatherTools.kt](Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/agents/weather/WeatherTools.kt)
- [Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/ui/screen/calculatorTool/CalculatorToolRoute.kt](Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/ui/screen/calculatorTool/CalculatorToolRoute.kt)
- [Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/ui/screen/calculatorTool/CalculatorToolScreen.kt](Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/ui/screen/calculatorTool/CalculatorToolScreen.kt)
- [Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/ui/screen/toolsList/ToolsListRoute.kt](Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/ui/screen/toolsList/ToolsListRoute.kt)
- [Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/ui/screen/toolsList/ToolsListScreen.kt](Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/ui/screen/toolsList/ToolsListScreen.kt)
- [Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/ui/screen/toolsList/util/AllToolsProvider.kt](Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/ui/screen/toolsList/util/AllToolsProvider.kt)
- [Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/ui/screen/weatherTool/WeatherToolRoute.kt](Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/ui/screen/weatherTool/WeatherToolRoute.kt)
- [Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/ui/screen/weatherTool/WeatherToolScreen.kt](Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/ui/screen/weatherTool/WeatherToolScreen.kt)

</details>



The **LeapKoogAgent** example demonstrates the integration of the [Koog open-source agent framework](https://docs.koog.ai) with the **Leap SDK** on Android. It showcases how to build autonomous agents capable of natural language understanding and multi-step tool invocation (function calling) using local models.

## Architecture Overview

The application follows the standard MVI (Model-View-Intent) pattern used across LeapSDK examples, but introduces an "Agent" layer that abstracts the Leap SDK's inference capabilities into Koog-compatible `AgentProvider` implementations.

### System Integration Diagram
The following diagram maps the high-level agentic concepts to the specific code entities implementing them.

**Agent System Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["'What is 1234 + 4321?'"]
        UserWeather["'Weather in New York'"]
    end

    subgraph "Code Entity Space: Agent Logic"
        direction TB
        CalculatorAgentProvider["CalculatorAgentProvider"]
        WeatherAgentProvider["WeatherAgentProvider"]
        AgentProvider["AgentProvider (Interface)"]
        
        CalculatorAgentProvider -- "implements" --> AgentProvider
        WeatherAgentProvider -- "implements" --> AgentProvider
    end

    subgraph "Code Entity Space: Tools"
        CalculatorTools["CalculatorTools (Object)"]
        WeatherTools["WeatherTools (Object)"]
        OpenMeteo["OpenMeteoClient"]
    end

    subgraph "LeapSDK & Koog Core"
        LeapSDK["getLeapLLMClient()"]
        Koog["AIAgent"]
        Executor["SingleLLMPromptExecutor"]
    end

    UserQuery --> CalculatorAgentProvider
    UserWeather --> WeatherAgentProvider
    CalculatorAgentProvider --> CalculatorTools
    WeatherAgentProvider --> WeatherTools
    WeatherTools --> OpenMeteo
    AgentProvider --> Koog
    Koog --> Executor
    Executor --> LeapSDK
```
Sources: [Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/agents/common/AgentProvider.kt:1-10](), [Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/agents/calculator/CalculatorAgentProvider.kt:26-36](), [Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/agents/calculator/CalculatorTools.kt:1-10](), [Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/agents/weather/WeatherTools.kt:1-10]()

---

## Agent Providers and Tools

The core of the integration lies in the `AgentProvider` interface, which bridges the Koog framework's agentic loop with the Leap SDK's model execution.

### Calculator Implementation
The `CalculatorAgentProvider` creates an `AIAgent` configured with a `strategy` for handling tool calls and assistant messages [Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/agents/calculator/CalculatorAgentProvider.kt:48-74](). It utilizes `CalculatorTools` to perform arithmetic operations like `PlusTool`, `MinusTool`, `DivideTool`, and `MultiplyTool` [Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/agents/calculator/CalculatorAgentProvider.kt:38-43]().

*   **Screen:** `CalculatorToolScreen` provides an input field for math expressions and displays the `toolCalls` and final `answer` [Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/ui/screen/calculatorTool/CalculatorToolScreen.kt:26-90]().
*   **ViewModel:** `CalculatorToolViewModel` handles the `Calculate` event and manages the agent's lifecycle via `provideAgent` [Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/ui/screen/calculatorTool/CalculatorToolRoute.kt:10-16]().

### Weather Implementation
The `WeatherAgentProvider` demonstrates a more complex agent that interacts with the `OpenMeteoClient` to fetch real-world data.

*   **Tools defined in `WeatherTools`:**
    *   `CurrentDatetimeTool`: Returns ISO-formatted date/time.
    *   `AddDatetimeTool`: Calculates date offsets (e.g., "tomorrow").
    *   `WeatherForecastTool`: Fetches data from the OpenMeteo API.
*   **UI:** `WeatherToolScreen` allows users to search for weather by city name, showing a loading state while the agent processes the request [Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/ui/screen/weatherTool/WeatherToolScreen.kt:25-81]().

---

## Data Flow and Navigation

The app uses a central `ToolsListScreen` to navigate between different specialized agents.

### Navigation and State Flow
```mermaid
graph LR
    subgraph "UI Layer"
        ToolsList["ToolsListScreen"]
        CalcScreen["CalculatorToolScreen"]
        WeatherScreen["WeatherToolScreen"]
    end

    subgraph "MVI State Management"
        ToolsListVM["ToolsListViewModel"]
        CalcVM["CalculatorToolViewModel"]
        WeatherVM["WeatherToolViewModel"]
    end

    subgraph "Navigation Logic"
        Event["ToolsListEvent.OnToolClick"]
    end

    ToolsList -- "onEvent" --> ToolsListVM
    ToolsListVM -- "trigger" --> Event
    Event -- "TOOL_ID_CALCULATOR" --> CalcScreen
    Event -- "TOOL_ID_WEATHER" --> WeatherScreen
```
Sources: [Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/ui/screen/toolsList/ToolsListScreen.kt:45-56](), [Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/ui/screen/toolsList/util/AllToolsProvider.kt:9-22](), [Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/ui/screen/toolsList/ToolsListRoute.kt:9-17]()

### Key Classes
| Class | Responsibility |
| :--- | :--- |
| `AllToolsProvider` | Lazy-loaded list of available tools (`TOOL_ID_CALCULATOR`, `TOOL_ID_WEATHER`) [Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/ui/screen/toolsList/util/AllToolsProvider.kt:9-22](). |
| `ToolListItem` | Composable representing a single tool entry in the list [Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/ui/screen/toolsList/ToolsListScreen.kt:62-91](). |
| `CalculatorAgentProvider` | Factory for creating calculator agents with `LeapModels.Chat.LFM2_1_2B_Tool` [Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/agents/calculator/CalculatorAgentProvider.kt:94](). |

---

## Model Setup and ADB Push Model

Unlike examples that use `LeapModelDownloader`, this agent example assumes the model is pre-provisioned on the device's filesystem to a specific path used by the Koog framework.

### Model Path Configuration
The agents look for model bundles in a hardcoded path defined in the `common` package:
*   **Path:** `/tmp/models` [Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/agents/common/Common.kt:18]()
*   **Model Name:** `lfm2-1.2b-tool.bundle` [Android/LeapKoogAgent/README.md:20]()

### Installation Instructions
To run the example, the model must be pushed via ADB to the specified directory:
```bash
adb push lfm2-1.2b-tool.bundle /tmp/models
```
Sources: [Android/LeapKoogAgent/README.md:17-23](), [Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/agents/common/Common.kt:18]()

## Dependencies

The project integrates Koog via both remote Maven dependencies and a local AAR file for the edge-optimized engine.

*   **Koog Agents:** `libs.koog.agents` [Android/LeapKoogAgent/app/build.gradle.kts:58]()
*   **Koog Edge Engine:** `libs/koog-edge-0.0.1.aar` [Android/LeapKoogAgent/app/build.gradle.kts:59]()
*   **Leap SDK Integration:** The agent uses `getLeapLLMClient(modelsPath)` to initialize the inference engine [Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/agents/calculator/CalculatorAgentProvider.kt:35]().

Sources: [Android/LeapKoogAgent/app/build.gradle.kts:58-60](), [Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/agents/calculator/CalculatorAgentProvider.kt:19-21]()

---

# Page: YouTubeSummarizer — Android Video Summarizer

# YouTubeSummarizer — Android Video Summarizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/YouTubeSummarizer/README.md](Android/YouTubeSummarizer/README.md)
- [Android/YouTubeSummarizer/app/build.gradle.kts](Android/YouTubeSummarizer/app/build.gradle.kts)
- [Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/Consts.kt](Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/Consts.kt)
- [Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/MainActivity.kt](Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/MainActivity.kt)
- [Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/MainViewModel.kt](Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/MainViewModel.kt)
- [Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/MainViewModelFactory.kt](Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/MainViewModelFactory.kt)
- [Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/data/dto/InnerTubeResponseDto.kt](Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/data/dto/InnerTubeResponseDto.kt)
- [Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/data/remote/TranscriptXmlParser.kt](Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/data/remote/TranscriptXmlParser.kt)
- [Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/data/remote/YouTubeApiService.kt](Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/data/remote/YouTubeApiService.kt)
- [Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/data/repository/ModelRepositoryImpl.kt](Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/data/repository/ModelRepositoryImpl.kt)
- [Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/data/repository/TranscriptRepositoryImpl.kt](Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/data/repository/TranscriptRepositoryImpl.kt)
- [Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/domain/usecase/GenerateTldrUseCase.kt](Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/domain/usecase/GenerateTldrUseCase.kt)
- [Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/ui/transcriptscreen/TranscriptViewModel.kt](Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/ui/transcriptscreen/TranscriptViewModel.kt)
- [Android/YouTubeSummarizer/app/src/test/java/com/tldw/app/data/remote/YouTubeApiServiceTest.kt](Android/YouTubeSummarizer/app/src/test/java/com/tldw/app/data/remote/YouTubeApiServiceTest.kt)

</details>



The **YouTubeSummarizer** (also known as **tl;dw**) application is an Android example demonstrating how to integrate local LLM inference with web-based data extraction. The app fetches transcripts from YouTube videos using the InnerTube API, parses them, and utilizes LeapSDK to generate concise, bulleted summaries locally on the device.

Sources: [Android/YouTubeSummarizer/README.md:1-2](), [Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/Consts.kt:8-10]()

## Architecture Overview

The application follows **Clean Architecture** principles, separating concerns into Data, Domain, and UI layers. It uses the **MVI (Model-View-Intent)** pattern for state management within the UI layer.

### System Data Flow
The following diagram illustrates the flow from a YouTube URL input to the final generated summary.

**YouTube Summarization Pipeline**
```mermaid
graph TD
    subgraph "UI Layer"
        "TranscriptScreen" -- "videoId" --> "TranscriptViewModel"
    end

    subgraph "Domain Layer (Use Cases)"
        "TranscriptViewModel" -- "invoke" --> "FetchTranscriptUseCase"
        "TranscriptViewModel" -- "invoke" --> "GenerateTldrUseCase"
    end

    subgraph "Data Layer (Repositories)"
        "FetchTranscriptUseCase" --> "TranscriptRepositoryImpl"
        "GenerateTldrUseCase" --> "ModelRepositoryImpl"
        
        "TranscriptRepositoryImpl" -- "HTTP POST" --> "YouTubeApiService"
        "YouTubeApiService" -- "JSON/XML" --> "TranscriptXmlParser"
        "ModelRepositoryImpl" -- "Inference" --> "ModelRunner"
    end

    subgraph "External/SDK"
        "YouTubeApiService" -.-> "YouTube_InnerTube_API"
        "ModelRunner" -.-> "LeapSDK_Core"
    end
```
Sources: [Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/data/repository/TranscriptRepositoryImpl.kt:20-23](), [Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/domain/usecase/GenerateTldrUseCase.kt:6-8](), [Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/ui/transcriptscreen/TranscriptViewModel.kt:1-50]()

## YouTube Data Integration

The app retrieves transcripts without requiring official YouTube Data API keys by interacting with the InnerTube endpoint used by the YouTube Android client.

### InnerTube API & Transcript Parsing
1.  **`YouTubeApiService`**: Handles low-level networking using `OkHttpClient`. It sends a POST request to the InnerTube `/v1/player` endpoint with a specific `ANDROID` client context [Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/data/remote/YouTubeApiService.kt:12-14]().
2.  **`TranscriptRepositoryImpl`**: Orchestrates the fetch logic. It parses the `InnerTubeResponseDto` to find available `captionTracks` [Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/data/repository/TranscriptRepositoryImpl.kt:38-45]().
3.  **`findBestCaptionTrack`**: Prioritizes manual transcripts over auto-generated (`asr`) ones to ensure higher summary quality [Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/data/repository/TranscriptRepositoryImpl.kt:88-110]().
4.  **`TranscriptXmlParser`**: Uses `XmlPullParser` to convert the raw YouTube XML format into a list of `TranscriptSnippetDto` objects, extracting timestamps and text [Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/data/remote/TranscriptXmlParser.kt:9-42]().

Sources: [Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/data/remote/YouTubeApiService.kt:36-50](), [Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/data/repository/TranscriptRepositoryImpl.kt:53-56]()

## Local LLM Inference Pipeline

Summarization is performed locally using the `LFM2-350M` model [Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/Consts.kt:6-7]().

### Model Management
The `ModelRepositoryImpl` manages the lifecycle of the local model using `LeapModelDownloader` and `ModelRunner`.

*   **Download**: `downloadModel()` returns a `Flow<DownloadProgress>` that tracks the percentage of the model downloaded to local storage [Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/data/repository/ModelRepositoryImpl.kt:45-71]().
*   **Loading**: `loadModel()` initializes the `ModelRunner` with the downloaded resources [Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/data/repository/ModelRepositoryImpl.kt:90-100]().
*   **Generation**: `generateTldr()` constructs a prompt containing the system instructions and the first 4,000 characters of the transcript [Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/data/repository/ModelRepositoryImpl.kt:110-117]().

**Inference Entity Mapping**
```mermaid
classDiagram
    class ModelRepositoryImpl {
        -LeapModelDownloader downloader
        -ModelRunner modelRunner
        +downloadModel() Flow~DownloadProgress~
        +loadModel() Result~Unit~
        +generateTldr(transcript) Flow~String~
    }
    class Consts {
        +String MODEL_NAME
        +String TLDR_SYSTEM_PROMPT
        +Int MAX_TRANSCRIPT_CHARS
    }
    class ChatMessage {
        +Role role
        +String textContent
    }
    ModelRepositoryImpl --> Consts : uses
    ModelRepositoryImpl --> ChatMessage : creates
```
Sources: [Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/data/repository/ModelRepositoryImpl.kt:20-24](), [Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/Consts.kt:5-10]()

## UI and Navigation

The app uses a state-driven navigation logic in `MainActivity` based on the model's availability.

### Screen Flow
1.  **Status Check**: `MainViewModel` checks if the model is already downloaded [Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/MainViewModel.kt:24-35]().
2.  **`ModelDownloadScreen`**: Displayed if `isModelDownloaded` is false. It handles the initial asset acquisition [Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/MainActivity.kt:53-55]().
3.  **`TranscriptScreen`**: The main interface where users enter a URL or receive one via a shared intent [Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/MainActivity.kt:47-51]().

### Shared Intent Handling
The app can be invoked from the YouTube app's "Share" menu. `MainActivity.resolveSharedUrl` extracts the URL from `Intent.EXTRA_TEXT` [Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/MainActivity.kt:62-67]().

Sources: [Android/YouTubeSummarizer/app/src/main/java/com/tldw/app/MainActivity.kt:34-59]()

## Testing Suite

The application includes a robust test suite focusing on the data and domain layers.

| Test Class | Target | Key Verifications |
| :--- | :--- | :--- |
| `YouTubeApiServiceTest` | `YouTubeApiService` | Validates InnerTube POST requests and XML fetch logic using `MockWebServer`. |
| `FetchTranscriptUseCaseTest` | `FetchTranscriptUseCase` | Ensures the use case correctly interacts with the repository and handles errors. |
| `TranscriptViewModelTest` | `TranscriptViewModel` | Tests MVI state transitions during transcript fetching and summary generation. |

Sources: [Android/YouTubeSummarizer/app/src/test/java/com/tldw/app/data/remote/YouTubeApiServiceTest.kt:1-20](), [Android/YouTubeSummarizer/app/build.gradle.kts:57-61]()

---

# Page: LeapVoiceAssistantDemo — Android Voice Assistant

# LeapVoiceAssistantDemo — Android Voice Assistant

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/LeapVoiceAssistantDemo/.gitignore](Android/LeapVoiceAssistantDemo/.gitignore)
- [Android/LeapVoiceAssistantDemo/app/build.gradle.kts](Android/LeapVoiceAssistantDemo/app/build.gradle.kts)
- [Android/LeapVoiceAssistantDemo/app/detekt-baseline.xml](Android/LeapVoiceAssistantDemo/app/detekt-baseline.xml)
- [Android/LeapVoiceAssistantDemo/app/src/main/AndroidManifest.xml](Android/LeapVoiceAssistantDemo/app/src/main/AndroidManifest.xml)
- [Android/LeapVoiceAssistantDemo/app/src/main/kotlin/ai/liquid/leap/uidemo/AudioPipeline.kt](Android/LeapVoiceAssistantDemo/app/src/main/kotlin/ai/liquid/leap/uidemo/AudioPipeline.kt)
- [Android/LeapVoiceAssistantDemo/app/src/main/kotlin/ai/liquid/leap/uidemo/MainActivity.kt](Android/LeapVoiceAssistantDemo/app/src/main/kotlin/ai/liquid/leap/uidemo/MainActivity.kt)
- [Android/LeapVoiceAssistantDemo/app/src/main/kotlin/ai/liquid/leap/uidemo/VoiceAssistantViewModel.kt](Android/LeapVoiceAssistantDemo/app/src/main/kotlin/ai/liquid/leap/uidemo/VoiceAssistantViewModel.kt)
- [Android/LeapVoiceAssistantDemo/app/src/main/res/drawable/leap_logo.xml](Android/LeapVoiceAssistantDemo/app/src/main/res/drawable/leap_logo.xml)
- [Android/LeapVoiceAssistantDemo/app/src/main/res/values/strings.xml](Android/LeapVoiceAssistantDemo/app/src/main/res/values/strings.xml)
- [Android/LeapVoiceAssistantDemo/app/src/main/res/values/themes.xml](Android/LeapVoiceAssistantDemo/app/src/main/res/values/themes.xml)
- [Android/LeapVoiceAssistantDemo/build.gradle.kts](Android/LeapVoiceAssistantDemo/build.gradle.kts)
- [Android/LeapVoiceAssistantDemo/gradle/libs.versions.toml](Android/LeapVoiceAssistantDemo/gradle/libs.versions.toml)

</details>



The `LeapVoiceAssistantDemo` is a full-screen Android application that demonstrates real-time, push-to-talk voice interaction using the Leap SDK. It leverages a specialized model (e.g., `LFM2.5-Audio-1.5B`) capable of processing and generating interleaved text and audio. The demo utilizes the `leap-ui` SDK for its "Orb" visualization and state management.

## System Architecture

The application follows the Model-View-Intent (MVI) pattern, where the UI emits intents to a central store, and the store updates a state flow that the UI observes.

### Data Flow and Component Interaction

The following diagram illustrates the relationship between the Android-specific audio implementations, the Leap SDK core, and the UI components.

**Voice Assistant Component Mapping**
```mermaid
graph TD
  subgraph "UI Layer (Compose)"
    "MainActivity" -- "observes" --> "VoiceAssistantStoreState"
    "MainActivity" -- "renders" --> "VoiceAssistantWidget"
    "VoiceAssistantWidget" -- "emits" --> "VoiceAssistantIntent"
  end

  subgraph "Business Logic (ViewModel)"
    "VoiceAssistantViewModel" -- "owns" --> "VoiceAssistantStore"
    "VoiceAssistantIntent" -- "dispatched to" --> "VoiceAssistantStore"
    "VoiceAssistantStore" -- "updates" --> "VoiceAssistantStoreState"
  end

  subgraph "Audio Pipeline (Android Implementation)"
    "AndroidAudioRecorder" -- "implements" --> "VoiceAudioRecorder"
    "AndroidAudioPlayer" -- "implements" --> "VoiceAudioPlayer"
    "VoiceAssistantStore" -- "controls" --> "VoiceAudioRecorder"
    "VoiceAssistantStore" -- "controls" --> "VoiceAudioPlayer"
  end

  subgraph "Leap SDK Core"
    "LeapVoiceConversation" -- "wraps" --> "Conversation"
    "VoiceAssistantStore" -- "calls" --> "LeapVoiceConversation"
    "LeapVoiceConversation" -- "yields" --> "MessageResponse"
  end

  "AndroidAudioRecorder" -- "samples" --> "LeapVoiceConversation"
  "MessageResponse" -- "audio chunks" --> "AndroidAudioPlayer"
```
**Sources:** [Android/LeapVoiceAssistantDemo/app/src/main/kotlin/ai/liquid/leap/uidemo/VoiceAssistantViewModel.kt:21-28](), [Android/LeapVoiceAssistantDemo/app/src/main/kotlin/ai/liquid/leap/uidemo/MainActivity.kt:74-78](), [Android/LeapVoiceAssistantDemo/app/src/main/kotlin/ai/liquid/leap/uidemo/AudioPipeline.kt:41-41](), [Android/LeapVoiceAssistantDemo/app/src/main/kotlin/ai/liquid/leap/uidemo/AudioPipeline.kt:180-180]()

## Audio Pipeline Implementation

The `AudioPipeline.kt` file contains the hardware-specific implementations for recording and playback required by the `VoiceAssistantStore`.

### AndroidAudioRecorder
`AndroidAudioRecorder` implements the `VoiceAudioRecorder` interface from the `leap-ui` SDK. It captures 16 kHz mono PCM float audio.

*   **Sampling:** It uses `AudioRecord` with `AudioFormat.ENCODING_PCM_FLOAT` [Android/LeapVoiceAssistantDemo/app/src/main/kotlin/ai/liquid/leap/uidemo/AudioPipeline.kt:88-94]().
*   **Amplitude Tracking:** It calculates the Root Mean Square (RMS) of the incoming buffer to update the `amplitude` property in real-time [Android/LeapVoiceAssistantDemo/app/src/main/kotlin/ai/liquid/leap/uidemo/AudioPipeline.kt:113-115](). This value (0.0 to 1.0) drives the Orb animation in the `VoiceAssistantWidget`.
*   **Lifecycle:** Recording is managed via a Coroutine `Job` that reads from the hardware buffer and appends to a list of samples until `stop()` or `cancel()` is called [Android/LeapVoiceAssistantDemo/app/src/main/kotlin/ai/liquid/leap/uidemo/AudioPipeline.kt:104-131]().

### AndroidAudioPlayer
`AndroidAudioPlayer` implements the `VoiceAudioPlayer` interface, handling the streaming playback of audio chunks generated by the model.

*   **Streaming:** It uses `AudioTrack` in streaming mode. Chunks are enqueued via a `Channel<FloatArray>` to manage backpressure [Android/LeapVoiceAssistantDemo/app/src/main/kotlin/ai/liquid/leap/uidemo/AudioPipeline.kt:181-184]().
*   **Buffer Management:** The implementation includes logic for RTF (Real-Time Factor) tracking and warmup delays to ensure smooth playback without underruns [Android/LeapVoiceAssistantDemo/app/src/main/kotlin/ai/liquid/leap/uidemo/AudioPipeline.kt:192-197]().

**Sources:** [Android/LeapVoiceAssistantDemo/app/src/main/kotlin/ai/liquid/leap/uidemo/AudioPipeline.kt:41-169](), [Android/LeapVoiceAssistantDemo/app/src/main/kotlin/ai/liquid/leap/uidemo/AudioPipeline.kt:180-213]()

## Voice Assistant Store and ViewModel

The `VoiceAssistantViewModel` acts as the orchestrator, wiring the UI store to the Leap SDK's model loading and conversation logic.

### Model Loading and Initialization
Upon initialization, the ViewModel uses `LeapDownloader` to acquire the `LFM2.5-Audio-1.5B` model [Android/LeapVoiceAssistantDemo/app/src/main/kotlin/ai/liquid/leap/uidemo/VoiceAssistantViewModel.kt:37-43]().

1.  **Manifest Resolution:** The downloader fetches the model manifest.
2.  **Progress Tracking:** Progress is reported back to the `VoiceAssistantStore` using `store.setModelProgress`, which updates the UI status text [Android/LeapVoiceAssistantDemo/app/src/main/kotlin/ai/liquid/leap/uidemo/VoiceAssistantViewModel.kt:45-52]().
3.  **Conversation Setup:** Once loaded, a `LeapVoiceConversation` is created. This class is an adapter that maps the standard Leap `Conversation` to the requirements of the `VoiceAssistantStore` [Android/LeapVoiceAssistantDemo/app/src/main/kotlin/ai/liquid/leap/uidemo/VoiceAssistantViewModel.kt:53-58]().

### Intent Dispatching
The UI interacts with the system solely through `VoiceAssistantIntent` objects passed to `vm.processIntent(intent)` [Android/LeapVoiceAssistantDemo/app/src/main/kotlin/ai/liquid/leap/uidemo/VoiceAssistantViewModel.kt:35-35](). Common intents include:
*   `StartRecording`: Triggered on button press.
*   `StopRecording`: Triggered on button release; initiates inference.
*   `CancelRecording`: Triggered if the user swipes away.

**Sources:** [Android/LeapVoiceAssistantDemo/app/src/main/kotlin/ai/liquid/leap/uidemo/VoiceAssistantViewModel.kt:17-61](), [Android/LeapVoiceAssistantDemo/app/src/main/kotlin/ai/liquid/leap/uidemo/MainActivity.kt:74-78]()

## UI Components

The `MainActivity` sets up a dark-themed environment and renders the `VoiceAssistantWidget`.

| Component | Description |
| :--- | :--- |
| `VoiceAssistantWidget` | Provided by `leap-ui`. Renders the animated Orb and handles touch interactions for recording [Android/LeapVoiceAssistantDemo/app/src/main/kotlin/ai/liquid/leap/uidemo/MainActivity.kt:74-78](). |
| `StatusText` | Displays the current state (e.g., "Downloading", "Ready", "Error") with color-coding [Android/LeapVoiceAssistantDemo/app/src/main/kotlin/ai/liquid/leap/uidemo/MainActivity.kt:89-91](). |
| `StatsText` | Displays real-time inference statistics such as tokens per second or RTF [Android/LeapVoiceAssistantDemo/app/src/main/kotlin/ai/liquid/leap/uidemo/MainActivity.kt:86-88](). |

**Sources:** [Android/LeapVoiceAssistantDemo/app/src/main/kotlin/ai/liquid/leap/uidemo/MainActivity.kt:40-97](), [Android/LeapVoiceAssistantDemo/app/src/main/res/values/themes.xml:4-8]()

## Configuration and Permissions

The application requires specific Android permissions and hardware configurations defined in the manifest and build files.

*   **Permissions:** `RECORD_AUDIO` for microphone access and `INTERNET` for model downloading [Android/LeapVoiceAssistantDemo/app/src/main/AndroidManifest.xml:4-5]().
*   **Min SDK:** Requires Android API 31 (Android 12) or higher [Android/LeapVoiceAssistantDemo/gradle/libs.versions.toml:12-12]().
*   **Dependencies:** Links against `ai.liquid.leap:leap-sdk`, `leap-model-downloader`, and `leap-ui` [Android/LeapVoiceAssistantDemo/app/build.gradle.kts:45-47]().

**Sources:** [Android/LeapVoiceAssistantDemo/app/src/main/AndroidManifest.xml:1-22](), [Android/LeapVoiceAssistantDemo/app/build.gradle.kts:37-49]()

---

# Page: iOS Examples

# iOS Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/RecipeGenerator/README.md](Android/RecipeGenerator/README.md)
- [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift](iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift)
- [iOS/LeapAudioDemo/project.yml](iOS/LeapAudioDemo/project.yml)
- [iOS/LeapChatExample/LeapChatExample/ChatStore.swift](iOS/LeapChatExample/LeapChatExample/ChatStore.swift)
- [iOS/LeapChatExample/project.yml](iOS/LeapChatExample/project.yml)
- [iOS/LeapSloganExample/LeapSloganExample/SloganGeneratable.swift](iOS/LeapSloganExample/LeapSloganExample/SloganGeneratable.swift)
- [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift](iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift)
- [iOS/LeapSloganExample/project.yml](iOS/LeapSloganExample/project.yml)
- [iOS/LeapVLMExample/project.yml](iOS/LeapVLMExample/project.yml)
- [iOS/README.md](iOS/README.md)
- [iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift](iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift)
- [iOS/RecipeGenerator/project.yml](iOS/RecipeGenerator/project.yml)

</details>



This page provides a high-level overview of the iOS example applications within the LeapSDK repository. These examples demonstrate how to integrate high-performance AI models into iOS applications using SwiftUI, the `@Observable` state management pattern, and the LeapSDK Swift interface.

The iOS examples are designed for modern Apple platforms, targeting **iOS 17.0** (or **iOS 18.0** for specific demos) to leverage the latest Swift concurrency features and observation frameworks [iOS/LeapChatExample/project.yml:6-7](), [iOS/RecipeGenerator/project.yml:12-13]().

### Shared Architectural Patterns

All iOS examples follow a consistent architectural pattern to ensure readability and maintainability:

*   **@Observable Stores**: State is managed using the modern Swift Observation framework. Each example features a "Store" or "ViewModel" (e.g., `ChatStore`, `SloganStore`, `AudioDemoStore`, `GeneratorViewModel`) that encapsulates the LeapSDK lifecycle, model loading, and inference logic [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:5-6](), [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift:9-10](), [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:19-21]().
*   **SwiftUI**: Interfaces are built entirely with SwiftUI, utilizing standard property wrappers to react to store changes.
*   **Async/Await**: The examples use Swift's structured concurrency to handle long-running tasks like model downloading via `Leap.shared.load` [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:33-34]() and streaming inference via `generateResponse` [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:119-121]().

### Project Infrastructure

The iOS project management is streamlined using **XcodeGen** and **Swift Package Manager (SPM)**. This approach avoids the common "merge conflict" issues associated with `.xcodeproj` files by generating them from a declarative `project.yml` configuration [iOS/LeapChatExample/project.yml:1-2]().

#### Build Configuration Mapping
| Feature | Implementation |
| :--- | :--- |
| **Project Generation** | `project.yml` processed by `xcodegen` [iOS/README.md:10-10]() |
| **Dependency Management** | Swift Package Manager via GitHub URL [iOS/LeapChatExample/project.yml:18-21]() |
| **Deployment Target** | iOS 17.0+ [iOS/LeapChatExample/project.yml:49-49]() |
| **SDK Integration** | Linked via `LeapModelDownloader` and `LeapSDKMacros` [iOS/LeapSloganExample/project.yml:32-36]() |

For details on the build system, Makefile commands, and local SDK linking, see [iOS Project Setup: XcodeGen and Swift Package Manager](#4.1).

### Core iOS Examples

The repository includes several specialized applications, each highlighting a different capability of the LeapSDK.

#### LeapChatExample — Multimodal Chat
A multimodal chat application supporting vision-enabled models like **LFM2.5-VL-1.6B** [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:34-34](). It demonstrates how to convert `UIImage` to `ChatMessageContent` [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:92-93]() and handle streaming chunks [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:125-126]().
*   **Key Entities**: `ChatStore`, `Conversation`, `ChatMessageContent.fromUIImage`.
*   For details, see [LeapChatExample — iOS Multimodal Chat](#4.2).

#### LeapSloganExample — Constrained Text Generation
Focuses on "Structured Output" using the `@Generatable` macro [iOS/LeapSloganExample/LeapSloganExample/SloganGeneratable.swift:6-7](). It ensures model output conforms to a `SloganResponse` JSON schema [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift:123-123]().
*   **Key Entities**: `SloganStore`, `SloganResponse`, `jsonSchemaConstraint`.
*   For details, see [LeapSloganExample — Structured Text Generation on iOS](#4.3).

#### LeapAudioDemo — Voice Conversations
Demonstrates real-time audio interaction using **LFM2.5-Audio-1.5B** [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:22-22](). It features interleaved text and audio response handling [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:194-201]().
*   **Key Entities**: `AudioDemoStore`, `AudioRecorder`, `AudioPlaybackManager`.
*   For details, see [LeapAudioDemo — iOS Audio Conversation](#4.4).

#### RecipeGenerator — Structured Data Models
A focused example of generating complex data structures. It defines a `Recipe` struct for ingredients and instructions, using `JSONDecoder` to parse model output into type-safe Swift objects [iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift:95-101]().
*   **Key Entities**: `GeneratorViewModel`, `Recipe`.
*   For details, see [RecipeGenerator — iOS Structured Output Example](#4.5).

#### LeapVoiceAssistantDemo — iOS Voice Assistant
A high-level widget-based example using the `LeapUi` framework. It provides a push-to-talk interface and real-time amplitude tracking.
*   For details, see [LeapVoiceAssistantDemo — iOS Voice Assistant](#4.6).

#### LeapVLMExample — iOS Vision-Language Model
A dedicated vision example that captures images via camera or library and uses a VLM to generate descriptions.
*   For details, see [LeapVLMExample — iOS Vision-Language Model](#4.7).

### Natural Language to Code Entity Mapping

The following diagrams bridge conceptual requirements to specific code entities.

#### Inference Pipeline Mapping
"I want to send a multimodal prompt and get a streaming response."

```mermaid
graph LR
    subgraph "Natural Language Space"
        A["User Input (Text + UIImage)"]
        B["Streaming Text Response"]
    end

    subgraph "Code Entity Space"
        A --> C["ChatMessageContent.fromUIImage()"]
        C --> D["ChatStore.send()"]
        D --> E["Conversation.generateResponse()"]
        E --> F["onEnum(of: response)"]
        F --> G["case .chunk(let chunk)"]
    end
```
Sources: [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:80-147]()

#### Project Definition Mapping
"I want to configure a project with specific binary dependencies and build flags."

```mermaid
graph TD
    subgraph "Natural Language Space"
        Req1["Require iOS 17"]
        Req2["Link Inference Libraries"]
        Req3["Download Models"]
    end

    subgraph "Code Entity Space"
        Req1 --> P1["deploymentTarget: '17.0'"]
        Req2 --> P2["OTHER_LDFLAGS: -linference_engine"]
        Req3 --> P3["product: LeapModelDownloader"]
        
        P1 -.-> YAML["project.yml"]
        P2 -.-> YAML
        P3 -.-> YAML
        YAML --> |"xcodegen generate"| X["Xcode Project"]
    end
```
Sources: [iOS/LeapChatExample/project.yml:1-51](), [iOS/README.md:208-229]()

### Configuration Summary

The iOS examples share a common target structure defined in `project.yml`.

| Target | Type | Role |
| :--- | :--- | :--- |
| `LeapChatExample` | `application` | Main UI and logic [iOS/LeapChatExample/project.yml:24-25]() |
| `LeapChatExampleTests` | `bundle.unit-test` | Logic verification [iOS/LeapChatExample/project.yml:70-71]() |
| `LeapChatExampleUITests` | `bundle.ui-testing` | XCUITest for interface [iOS/LeapChatExample/project.yml:83-84]() |

All targets require specific `OTHER_LDFLAGS` to link the underlying C++ inference engine [iOS/LeapChatExample/project.yml:50-50](), [iOS/LeapSloganExample/project.yml:51-51]().

Sources: [iOS/LeapChatExample/project.yml:1-95](), [iOS/LeapSloganExample/project.yml:1-70](), [iOS/LeapAudioDemo/project.yml:1-74](), [iOS/RecipeGenerator/project.yml:1-36](), [iOS/LeapVLMExample/project.yml:1-64](), [iOS/README.md:1-244]()

---

# Page: iOS Project Setup: XcodeGen and Swift Package Manager

# iOS Project Setup: XcodeGen and Swift Package Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/RecipeGenerator/README.md](Android/RecipeGenerator/README.md)
- [iOS/LeapAudioDemo/project.yml](iOS/LeapAudioDemo/project.yml)
- [iOS/LeapChatExample/LeapChatExample/ChatStore.swift](iOS/LeapChatExample/LeapChatExample/ChatStore.swift)
- [iOS/LeapChatExample/Resources/Info.plist](iOS/LeapChatExample/Resources/Info.plist)
- [iOS/LeapChatExample/project.yml](iOS/LeapChatExample/project.yml)
- [iOS/LeapSloganExample/project.yml](iOS/LeapSloganExample/project.yml)
- [iOS/LeapVLMExample/project.yml](iOS/LeapVLMExample/project.yml)
- [iOS/README.md](iOS/README.md)
- [iOS/RecipeGenerator/project.yml](iOS/RecipeGenerator/project.yml)

</details>



This page explains the configuration and build infrastructure for the iOS example applications in the LeapSDK-Examples repository. The project uses **XcodeGen** for project file generation and **Swift Package Manager (SPM)** for dependency management, ensuring a consistent and reproducible environment across different example apps.

## Project Configuration with XcodeGen

Instead of committing fragile `.xcodeproj` files directly, each iOS example defines its structure in a `project.yml` file. XcodeGen processes this YAML to generate the actual Xcode project.

### Structure of project.yml
The configuration typically includes:
*   **Deployment Target**: Most examples target **iOS 17.0** or higher to support the latest Swift features and `@Observable` macros [iOS/LeapChatExample/project.yml:6-7](). `RecipeGenerator` targets **iOS 18.0** [iOS/RecipeGenerator/project.yml:12-13]().
*   **Packages**: The `LeapSDK` is integrated via its official GitHub repository at a specific version (e.g., `0.10.0`) [iOS/LeapChatExample/project.yml:18-21]().
*   **Targets**: Defines the application, unit tests, and UI tests [iOS/LeapChatExample/project.yml:23-85]().
*   **Build Settings**: Configures bundle identifiers, Swift versions (5.9+), and library search paths [iOS/LeapChatExample/project.yml:43-51]().

### Info.plist Generation
For newer examples like `LeapSloganExample` and `LeapAudioDemo`, the `Info.plist` is generated automatically by Xcode based on keys defined in `project.yml`. This includes critical permissions such as `NSMicrophoneUsageDescription` for audio capture [iOS/LeapAudioDemo/project.yml:44-50](). Older or more complex examples may use a static file [iOS/LeapChatExample/project.yml:46-46]().

**Project Configuration Flow**

```mermaid
graph TD
    subgraph "Input Files"
        YML["project.yml"]
        SRC["Swift Source Files"]
        ASSETS["Assets.xcassets"]
    end

    subgraph "Generation Step"
        XG["XcodeGen"]
    end

    subgraph "Output Artifacts"
        PROJ["Example.xcodeproj"]
        PLIST["Generated Info.plist"]
    end

    YML --> XG
    XG --> PROJ
    XG --> PLIST
    SRC --> PROJ
    ASSETS --> PROJ
```
Sources: [iOS/LeapChatExample/project.yml:1-80](), [iOS/LeapAudioDemo/project.yml:43-53]()

## Dependency Management: LeapSDK

The examples link against the **LeapSDK** using Swift Package Manager. The SDK is fetched from the official repository [iOS/LeapChatExample/project.yml:19-21]().

### Binary XCFrameworks and Linking
The SDK contains binary components that require specific linker flags in the `project.yml` to function correctly. Every example must include:
*   **OTHER_LDFLAGS**: Specifically `-linference_engine` and `-linference_engine_llamacpp_backend` to link the underlying C++ inference logic [iOS/LeapChatExample/project.yml:50-50]().
*   **LD_RUNPATH_SEARCH_PATHS**: Configured to find the nested frameworks within the `LeapSDK.framework` bundle [iOS/LeapChatExample/project.yml:51-51]().

### Product Targets
The examples consume different products from the `LeapSDK` package:
*   **LeapModelDownloader**: Included in all examples to handle manifest-based model acquisition [iOS/LeapChatExample/project.yml:41-42]().
*   **LeapSDKMacros**: Included in examples like `LeapSloganExample` to enable `@Generatable` and `@Guide` for structured output [iOS/LeapSloganExample/project.yml:35-36]().

**SDK Dependency Graph**

```mermaid
graph LR
    subgraph "App Target"
        APP["LeapChatExample"]
    end

    subgraph "Swift Package Manager"
        SDK_PKG["LeapSDK Package"]
    end

    subgraph "Products"
        LMD["LeapModelDownloader"]
        MACROS["LeapSDKMacros"]
    end

    APP -- "depends on" --> SDK_PKG
    SDK_PKG -- "provides" --> LMD
    SDK_PKG -- "provides" --> MACROS
```
Sources: [iOS/LeapChatExample/project.yml:18-21](), [iOS/LeapSloganExample/project.yml:32-36]()

## Automation with Makefile

Each example provides a `Makefile` to standardize the development workflow. This abstracts the `xcodegen` and `xcodebuild` commands [iOS/README.md:96-104]().

| Command | Action |
| :--- | :--- |
| `make setup` | Runs `xcodegen generate` to create the `.xcodeproj` file [iOS/README.md:99-99](). |
| `make open` | Opens the generated project in Xcode [iOS/README.md:103-103](). |
| `make build` | Compiles the project using `xcodebuild` [iOS/README.md:100-100](). |
| `make run` | Builds and launches the app on a connected simulator [iOS/README.md:101-101](). |
| `make clean` | Removes generated project files and build artifacts [iOS/README.md:102-102](). |

Sources: [iOS/README.md:96-104]()

## Target Requirements and Build Settings

The examples are configured with specific settings to support on-device AI and the KMP-based SDK:

1.  **Deployment Target**: Typically set to **iOS 17.0** [iOS/LeapChatExample/project.yml:7-7](). This is required for the `@Observable` macro used in `ChatStore` [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:5-6]().
2.  **Swift Version**: Hardcoded to **5.9** or higher in the `project.yml` settings [iOS/LeapChatExample/project.yml:48-48]().
3.  **Code Signing**: A `postBuildScript` is included in all `project.yml` files to manually sign nested `.dylib` files within the `LeapSDK.framework` to ensure they can be loaded at runtime on physical devices [iOS/LeapChatExample/project.yml:57-68]().
4.  **Entitlements**: `LeapAudioDemo` includes `UIBackgroundModes` set to `audio` and `NSMicrophoneUsageDescription` [iOS/LeapAudioDemo/project.yml:50-51]().

**Build Setting Entity Map**

```mermaid
graph TD
    subgraph "project.yml [Code Entity]"
        DEPLOY["deploymentTarget: 17.0"]
        SWIFT["SWIFT_VERSION: 5.9"]
        LDFLAGS["OTHER_LDFLAGS: -linference_engine"]
        SIGN["postBuildScripts: Sign nested dylibs"]
    end

    subgraph "Xcode Build System [System Name]"
        IPHONE_TARGET["IPHONEOS_DEPLOYMENT_TARGET"]
        LANG_VER["Swift Language Version"]
        LINKER["Linker Flags"]
        CODESIGN["Code Signing Identity"]
    end

    DEPLOY -- "maps to" --> IPHONE_TARGET
    SWIFT -- "maps to" --> LANG_VER
    LDFLAGS -- "configures" --> LINKER
    SIGN -- "invokes" --> CODESIGN
```
Sources: [iOS/LeapChatExample/project.yml:6-7](), [iOS/LeapChatExample/project.yml:48-51](), [iOS/LeapChatExample/project.yml:57-68]()

---

# Page: LeapChatExample — iOS Multimodal Chat

# LeapChatExample — iOS Multimodal Chat

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/RecipeGenerator/README.md](Android/RecipeGenerator/README.md)
- [iOS/LeapAudioDemo/project.yml](iOS/LeapAudioDemo/project.yml)
- [iOS/LeapChatExample/LeapChatExample/ChatInputView.swift](iOS/LeapChatExample/LeapChatExample/ChatInputView.swift)
- [iOS/LeapChatExample/LeapChatExample/ChatStore.swift](iOS/LeapChatExample/LeapChatExample/ChatStore.swift)
- [iOS/LeapChatExample/LeapChatExample/MessageBubble.swift](iOS/LeapChatExample/LeapChatExample/MessageBubble.swift)
- [iOS/LeapChatExample/LeapChatExample/MessageRow.swift](iOS/LeapChatExample/LeapChatExample/MessageRow.swift)
- [iOS/LeapChatExample/project.yml](iOS/LeapChatExample/project.yml)
- [iOS/LeapSloganExample/project.yml](iOS/LeapSloganExample/project.yml)
- [iOS/LeapVLMExample/project.yml](iOS/LeapVLMExample/project.yml)
- [iOS/README.md](iOS/README.md)
- [iOS/RecipeGenerator/project.yml](iOS/RecipeGenerator/project.yml)

</details>



The `LeapChatExample` demonstrates a full-featured multimodal chat application for iOS. It utilizes the `LeapSDK` to run large language models (LLMs) and vision-language models (VLMs) locally on-device. The example covers the complete lifecycle of an AI chat interface, including model downloading, conversation state management, image input processing, and streaming response handling.

## State Management with ChatStore

The application uses the Swift `@Observable` macro to manage state within the `ChatStore` class. This class acts as the central hub for UI state, SDK interactions, and data persistence for the current session [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:5-6]().

### Key State Properties
- `messages`: An array of `MessageBubble` objects representing the chat history [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:8]().
- `input`: The current text in the user's input field [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:7]().
- `attachedImage`: A `UIImage` currently staged for the next message [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:12]().
- `modelRunner`: The `ModelRunner` instance provided by `LeapSDK` after successful initialization [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:15]().
- `conversation`: The active `Conversation` object that maintains context across multiple turns [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:14]().

### Model Lifecycle
The `setupModel()` function initializes the SDK. It uses `Leap.shared.load` with a manifest-based approach to download and load the `LFM2.5-VL-1.6B` model, which supports both text and vision [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:33-35](). The context size is explicitly reduced to `4096` to accommodate mobile memory constraints [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:37]().

**Data Flow: Model Initialization**
| Step | Action | Code Entity |
| :--- | :--- | :--- |
| 1 | Trigger Setup | `ChatStore.setupModel()` [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:18]() |
| 2 | Load Model | `Leap.shared.load(model:quantization:options:progress:)` [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:33-40]() |
| 3 | Track Progress | `progress` closure updating `messages` [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:40-55]() |
| 4 | Initialize Context | `Conversation(modelRunner:history:)` [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:58]() |

**Sources:** [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:1-77](), [iOS/README.md:30-46]()

## Multimodal Input Pipeline

The example supports multimodal inputs by combining text and images into a single `ChatMessage`.

### Image Processing
Images are selected via `PhotosPicker` and loaded into the `ChatStore` using `loadImageFrom(item:)` [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:157-165](). Before sending, the `UIImage` is converted into a format compatible with the SDK using `ChatMessageContent.fromUIImage(image)` [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:92]().

### Message Composition
When the `send()` function is called, it constructs a `ChatMessage_withArray` with a role of `.user` and an array of `ChatMessageContent` [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:80-105](). This array can contain both `.text` and image content [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:102]().

**Pipeline: Input to SDK**
```mermaid
graph TD
    A["PhotosPicker / TextField"] -->|"UIImage / String"| B["ChatStore.send()"]
    B --> C{"Has Image?"}
    C -- "Yes" --> D["ChatMessageContent.fromUIImage(image)"]
    C -- "No" --> E["ChatMessageContent.text(trimmed)"]
    D --> F["ChatMessage_withArray(role: .user, content: [...])"]
    E --> F
    F --> G["Conversation.generateResponse(message:...)"]
```
**Sources:** [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:80-119](), [iOS/LeapChatExample/LeapChatExample/ChatInputView.swift:36-48]()

## Streaming Response Handling

The SDK returns responses as an `AsyncThrowingStream` of `MessageResponse` variants. `ChatStore` iterates over this stream to provide real-time UI updates [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:119-121]().

### Stream Processing Logic
1. **Chunk Handling**: As `.chunk` values arrive, they are appended to `currentAssistantMessage` to show the model "typing" [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:125-126]().
2. **Completion**: When `.complete` is received, the final concatenated text is extracted from the `fullMessage` and added as a permanent `MessageBubble` in the `messages` array [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:129-142]().
3. **Error Handling**: Any stream errors are caught and displayed as system messages in the chat UI [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:148-153]().

**Sources:** [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:119-154]()

## UI Components

The UI is built with SwiftUI and follows a standard chat architecture.

| Component | File | Responsibility |
| :--- | :--- | :--- |
| `MessageRow` | `MessageRow.swift` | Determines alignment (left/right) and renders text and/or images [iOS/LeapChatExample/LeapChatExample/MessageRow.swift:3-54](). |
| `MessageBubble` | `MessageBubble.swift` | Data model for a single chat entry, including UUID and timestamp [iOS/LeapChatExample/LeapChatExample/MessageBubble.swift:4-16](). |
| `ChatInputView` | `ChatInputView.swift` | Contains the `TextField`, `PhotosPicker`, and the image preview/removal logic [iOS/LeapChatExample/LeapChatExample/ChatInputView.swift:4-76](). |

**Component Hierarchy and SDK Association**
```mermaid
graph TD
    subgraph "SwiftUI View Space"
        CV["ContentView"] --> MLV["MessagesListView"]
        CV --> CIV["ChatInputView"]
        MLV --> MR["MessageRow"]
        CIV --> PP["PhotosPicker"]
    end

    subgraph "Logic & SDK Space"
        CS["ChatStore (@Observable)"]
        MB["MessageBubble (Struct)"]
        LR["LeapSDK.ModelRunner"]
        LC["LeapSDK.Conversation"]
    end

    CV -.->|"owns"| CS
    MR -.->|"renders"| MB
    CS -.->|"manages"| MB
    CS -.->|"calls"| LR
    CS -.->|"holds"| LC
```
**Sources:** [iOS/LeapChatExample/LeapChatExample/MessageRow.swift:1-54](), [iOS/LeapChatExample/LeapChatExample/ChatInputView.swift:1-76](), [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:5-15]()

## Project Configuration and Testing

The project is configured using `XcodeGen` via `project.yml`. It targets **iOS 17.0** to utilize the latest Swift concurrency features and the `@Observable` macro [iOS/LeapChatExample/project.yml:6-7]().

### Targets
- **LeapChatExample**: The main application target, depending on the `LeapSDK` package [iOS/LeapChatExample/project.yml:24-41]().
- **LeapChatExampleTests**: Unit test bundle for testing `ChatStore` logic [iOS/LeapChatExample/project.yml:70-81]().
- **LeapChatExampleUITests**: UI testing bundle for automated interface verification [iOS/LeapChatExample/project.yml:83-94]().

### SDK Dependency
The example links to `LeapSDK` as a remote package at version `0.10.0` [iOS/LeapChatExample/project.yml:18-21](). It specifically depends on the `LeapModelDownloader` product [iOS/LeapChatExample/project.yml:42]().

### Build Settings
A `postBuildScript` is included to sign nested LeapSDK dylibs, ensuring compatibility with real device deployment [iOS/LeapChatExample/project.yml:57-68](). Linking requires specific `OTHER_LDFLAGS` for the inference engine backends [iOS/LeapChatExample/project.yml:50]().

**Sources:** [iOS/LeapChatExample/project.yml:1-94](), [iOS/README.md:81-85]()

---

# Page: LeapSloganExample — Structured Text Generation on iOS

# LeapSloganExample — Structured Text Generation on iOS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift](iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift)
- [iOS/LeapSloganExample/LeapSloganExample/SloganGeneratable.swift](iOS/LeapSloganExample/LeapSloganExample/SloganGeneratable.swift)
- [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift](iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift)
- [iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift](iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift)

</details>



The **LeapSloganExample** demonstrates how to use the LeapSDK on iOS to perform **constrained generation**, forcing a Large Language Model (LLM) to produce structured JSON output that conforms to a specific Swift schema. This example specifically implements a marketing slogan generator that returns detailed business branding information in a machine-readable format.

## Architectural Overview

The application follows the standard iOS `@Observable` pattern used across the LeapSDK examples. It separates the UI layer from the inference logic, which is encapsulated within the `SloganStore`.

### Key Components

| Component | Role |
| :--- | :--- |
| `SloganResponse` | A Swift `struct` defining the expected JSON schema using LeapSDK macros. |
| `SloganStore` | Manages the model lifecycle, handles the `Conversation` stream, and parses structured output. |
| `ContentView` | The SwiftUI interface for user input and displaying formatted results. |

### Data Flow: Structured Generation

The following diagram illustrates the flow from a natural language business description to a structured Swift object.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'A high-end coffee shop'"]
        SystemPrompt["'You are a marketing expert...'"]
    end

    subgraph "Code Entity Space (LeapSloganExample)"
        Store["SloganStore"]
        Runner["ModelRunner (LFM2.5-1.2B-Instruct)"]
        Conv["Conversation"]
        Schema["SloganResponse (@Generatable)"]
        Parser["JSONDecoder"]
        Options["GenerationOptions"]
    end

    UserPrompt --> Store
    Store -- "jsonSchemaConstraint = SloganResponse.jsonSchema()" --> Options
    Options --> Conv
    Conv -- "generateResponse(message:options:)" --> Runner
    Runner -- "JSON Chunk Stream" --> Store
    Store -- "jsonResponse.data" --> Parser
    Parser -- "decode" --> Schema
    Schema -- "formattedOutput" --> Store
```
Sources: [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift:122-154](), [iOS/LeapSloganExample/LeapSloganExample/SloganGeneratable.swift:5-24]()

---

## Defining the Schema: @Generatable and @Guide

The LeapSDK uses Swift macros to bridge the gap between Swift types and the LLM's JSON schema constraints. 

### SloganResponse Implementation
The `SloganResponse` struct uses the `@Generatable` macro to designate it as a target for constrained generation. Each property is annotated with a `@Guide` macro, which provides the LLM with semantic instructions on what data should populate that specific field.

```swift
@Generatable("Generate creative marketing slogans for a business")
struct SloganResponse: Codable {
  @Guide("The name or type of the business")
  let businessName: String

  @Guide("A short, catchy slogan for the business (max 10 words)")
  let shortSlogan: String
  
  @Guide("A longer, descriptive tagline (max 20 words)")
  let longTagline: String

  @Guide("Key selling points or benefits (3-5 items)")
  let keyBenefits: [String]

  @Guide("Target audience for this slogan")
  let targetAudience: String

  @Guide("Emotional tone of the slogan (e.g., professional, playful, inspiring)")
  let tone: String
}
```
Sources: [iOS/LeapSloganExample/LeapSloganExample/SloganGeneratable.swift:5-25]()

By using these macros, the SDK automatically generates the necessary JSON schema via `SloganResponse.jsonSchema()` which is passed to the inference engine via `GenerationOptions` [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift:122-123]().

---

## The SloganStore Implementation

The `SloganStore` class manages the state and logic for the slogan generation process.

### Model Loading
The example utilizes the `LFM2.5-1.2B-Instruct` model, which is optimized for instruction following and structured output. The model is loaded via `Leap.shared.load` using a manifest-based downloading approach.

```swift
modelRunner = try await Leap.shared.load(
  model: "LFM2.5-1.2B-Instruct",
  quantization: "Q4_0",
  progress: { [weak self] progress, speed in
    // Update UI with progress
  }
)
```
Sources: [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift:34-48]()

### Constrained Generation Logic
The core logic resides in `generateSlogans()`. It configures `GenerationOptions` with the target schema before starting the stream.

1.  **Set Response Format**: The store assigns the generated JSON schema to `options.jsonSchemaConstraint` [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift:122-123]().
2.  **Accumulate Stream**: Unlike standard chat, the JSON chunks are accumulated into a `jsonResponse` string [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift:135-150]().
3.  **Decode**: Once the stream is complete, the string is converted to `Data` and decoded using a standard `JSONDecoder` [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift:153-154]().

### Fallback Mechanism
If the constrained generation fails (e.g., due to a parsing error or model interruption), the store implements a fallback to a regular `Conversation` without schema constraints to ensure the user still receives a response.

**Inference Pipeline and Fallback**
```mermaid
sequenceDiagram
    participant U as User
    participant S as SloganStore
    participant C as Conversation
    participant M as ModelRunner

    U->>S: generateSlogans()
    S->>C: options.jsonSchemaConstraint = SloganResponse.jsonSchema()
    S->>C: generateResponse(message, options)
    C->>M: Start Inference (JSON mode)
    M-->>S: Stream JSON Chunks
    S->>S: Accumulate chunks
    Note over S: On Stream Completion
    S->>S: JSONDecoder.decode()
    alt Decoding Success
        S->>U: Display formatted SloganResponse
    else Decoding Failure
        S->>C: generateResponse(message) (No Constraints)
        C-->>S: Stream Raw Text
        S->>U: Display Raw Text (Fallback)
    end
```
Sources: [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift:110-205]()

---

## Project Configuration

The project is managed via `project.yml` and XcodeGen. It targets iOS 17.0 and links against the `LeapSDK` and `LeapSDKMacros` packages.

| Setting | Value |
| :--- | :--- |
| **Deployment Target** | iOS 17.0 |
| **Model Used** | LFM2.5-1.2B-Instruct |
| **Quantization** | Q4_0 |
| **SDK Dependency** | LeapSDK (Local Package) |

Sources: [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift:35-36](), [iOS/LeapSloganExample/LeapSloganExample/SloganGeneratable.swift:2-3]()

---

# Page: LeapAudioDemo — iOS Audio Conversation

# LeapAudioDemo — iOS Audio Conversation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iOS/LeapAudioDemo/LeapAudioDemo/Assets.xcassets/AccentColor.colorset/Contents.json](iOS/LeapAudioDemo/LeapAudioDemo/Assets.xcassets/AccentColor.colorset/Contents.json)
- [iOS/LeapAudioDemo/LeapAudioDemo/Assets.xcassets/AppIcon.appiconset/Contents.json](iOS/LeapAudioDemo/LeapAudioDemo/Assets.xcassets/AppIcon.appiconset/Contents.json)
- [iOS/LeapAudioDemo/LeapAudioDemo/Assets.xcassets/Contents.json](iOS/LeapAudioDemo/LeapAudioDemo/Assets.xcassets/Contents.json)
- [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoApp.swift](iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoApp.swift)
- [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift](iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift)
- [iOS/LeapAudioDemo/LeapAudioDemo/AudioPlaybackManager.swift](iOS/LeapAudioDemo/LeapAudioDemo/AudioPlaybackManager.swift)
- [iOS/LeapAudioDemo/LeapAudioDemo/AudioRecorder.swift](iOS/LeapAudioDemo/LeapAudioDemo/AudioRecorder.swift)
- [iOS/LeapAudioDemo/LeapAudioDemo/Resources/.gitkeep](iOS/LeapAudioDemo/LeapAudioDemo/Resources/.gitkeep)
- [iOS/LeapAudioDemo/LeapAudioDemo/Views/AudioDemoView.swift](iOS/LeapAudioDemo/LeapAudioDemo/Views/AudioDemoView.swift)
- [iOS/LeapAudioDemo/Makefile](iOS/LeapAudioDemo/Makefile)
- [iOS/LeapAudioDemo/README.md](iOS/LeapAudioDemo/README.md)
- [iOS/LeapSloganExample/LeapSloganExample/SloganGeneratable.swift](iOS/LeapSloganExample/LeapSloganExample/SloganGeneratable.swift)
- [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift](iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift)
- [iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift](iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift)

</details>



The **LeapAudioDemo** example demonstrates a full-duplex audio conversation interface on iOS using the `LFM2.5-Audio-1.5B` model [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:22-22](). It features real-time PCM audio capture via `AVFoundation`, streaming audio playback with `AVAudioEngine`, and the ability to handle interleaved text and audio responses from the model.

## Architectural Overview

The application follows a reactive architecture centered around the `AudioDemoStore`, which manages the lifecycle of the model, the state of the conversation, and the coordination between recording and playback subsystems.

### Audio Conversation Data Flow

The following diagram illustrates the path from microphone input to model inference and back to the speaker.

**Audio Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Capture Space"
        A["AudioRecorder (AVAudioEngine)"] -- "PCM Float Samples" --> B["AudioDemoStore.sendAudioPrompt()"]
    end

    subgraph "LeapSDK Space"
        B -- "ChatMessageContent.fromFloatSamples" --> C["Conversation.generateResponse()"]
        C -- "AsyncThrowingStream<MessageResponse>" --> D["AudioDemoStore.handle(event)"]
    end

    subgraph "Playback Space"
        D -- ".audioSample(samples)" --> E["AudioPlaybackManager.enqueue()"]
        D -- ".complete(message)" --> F["AudioPlaybackManager.play(wavData)"]
        E -- "AVAudioPCMBuffer" --> G["AVAudioPlayerNode"]
        F -- "AVAudioFile (Temporary)" --> G
    end
```
Sources: [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:130-153](), [iOS/LeapAudioDemo/LeapAudioDemo/AudioRecorder.swift:29-41](), [iOS/LeapAudioDemo/LeapAudioDemo/AudioPlaybackManager.swift:22-47]()

### Entity Mapping: Natural Language to Code

The following diagram maps high-level conversation concepts to their specific implementations in the LeapAudioDemo codebase.

**Code Entity Mapping**
```mermaid
classDiagram
    class "Conversation Concept" {
        +Speech Capture
        +Model Inference
        +Audio Output
        +State Management
    }

    class AudioRecorder {
        +start()
        +stop()
        +capture()
    }

    class Conversation {
        +generateResponse(message)
    }

    class AudioPlaybackManager {
        +enqueue(samples, sampleRate)
        +play(wavData)
    }

    class AudioDemoStore {
        +messages: [AudioDemoMessage]
        +isRecording: Bool
        +handle(event: MessageResponse)
    }

    "Conversation Concept" --> AudioRecorder : "Captures via"
    "Conversation Concept" --> Conversation : "Processes via"
    "Conversation Concept" --> AudioPlaybackManager : "Renders via"
    "Conversation Concept" --> AudioDemoStore : "Orchestrated by"
```
Sources: [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:19-37](), [iOS/LeapAudioDemo/LeapAudioDemo/AudioRecorder.swift:4-10](), [iOS/LeapAudioDemo/LeapAudioDemo/AudioPlaybackManager.swift:4-6]()

## State Management: AudioDemoStore

The `AudioDemoStore` is the central `@Observable` actor-isolated class that maintains the UI state and interacts with `LeapSDK` [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:19-21]().

### Key Responsibilities
- **Model Initialization**: Loads the `LFM2.5-Audio-1.5B` model with `Q4_0` quantization, using `LiquidInferenceEngineManifestOptions` to configure a 1024 token context size [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:52-58]().
- **Message Management**: Stores a list of `AudioDemoMessage` objects containing both text and optional binary audio data [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:6-17]().
- **Stream Handling**: Processes the `AsyncThrowingStream` from `Conversation.generateResponse`, dispatching text chunks to the UI and audio samples to the playback manager [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:171-191]().

Sources: [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:19-41]()

## Audio Subsystems

### AudioRecorder (Capture)
The `AudioRecorder` uses `AVAudioEngine` to capture raw PCM audio from the microphone [iOS/LeapAudioDemo/LeapAudioDemo/AudioRecorder.swift:4-5]().
- **Implementation**: It installs a tap on the `inputNode`'s bus 0 with a buffer size of 1024 [iOS/LeapAudioDemo/LeapAudioDemo/AudioRecorder.swift:28-29]().
- **Format**: Captures at the hardware's native sample rate (stored in `capturedSampleRate`) and collects `Float` samples in a thread-safe queue [iOS/LeapAudioDemo/LeapAudioDemo/AudioRecorder.swift:25-41]().
- **SDK Integration**: Samples are converted to the SDK format via `ChatMessageContent.fromFloatSamples(samples, sampleRate: sampleRate)` [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:136-136]().

### AudioPlaybackManager (Streaming Playback)
The `AudioPlaybackManager` manages an `AVAudioPlayerNode` and handles two types of playback:
1. **Streaming**: `enqueue(samples:sampleRate:)` schedules `AVAudioPCMBuffer` segments as they arrive from the model stream [iOS/LeapAudioDemo/LeapAudioDemo/AudioPlaybackManager.swift:22-47]().
2. **Static**: `play(wavData:)` writes received `Data` to a temporary WAV file and plays it back using `AVAudioFile` [iOS/LeapAudioDemo/LeapAudioDemo/AudioPlaybackManager.swift:49-78]().

Sources: [iOS/LeapAudioDemo/LeapAudioDemo/AudioRecorder.swift:1-71](), [iOS/LeapAudioDemo/LeapAudioDemo/AudioPlaybackManager.swift:1-141]()

## Implementation Details

### Interleaved Response Handling
The model returns a stream of `MessageResponse` variants. `AudioDemoStore` implements a `handle(_:)` function to process these:

| Response Variant | Action |
| :--- | :--- |
| `.chunk(text)` | Appends text to `streamingText` for real-time UI display [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:195-196](). |
| `.audioSample(samples, rate)` | Immediately passes samples to `playbackManager.enqueue` for low-latency audio [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:199-201](). |
| `.reasoningChunk` | Updates status to "Thinking..." [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:197-198](). |
| `.complete(completion)` | Aggregates the final message and persists it to the history via `finish(with:)` [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:204-205](). |

### Configuration and Session Management
- **Audio Session**: `AVAudioSession` is configured with `.playAndRecord` and `.defaultToSpeaker` to ensure audio routes correctly during simultaneous recording and playback [iOS/LeapAudioDemo/LeapAudioDemo/AudioRecorder.swift:15-19]().
- **Lifecycle**: The `AudioPlaybackManager` prepares the session during `init` [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:40-41](). Recording is toggled via `toggleRecording()`, which manages the `AudioRecorder` state [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:100-118]().

## UI Components: AudioDemoView
The interface is built with SwiftUI and consists of:
- **Message List**: Displays `AudioDemoMessage` bubbles. Assistant messages with `audioData` include a "Play audio" button that triggers `store.playAudio(audioData)` [iOS/LeapAudioDemo/LeapAudioDemo/Views/AudioDemoView.swift:14-37]().
- **Control Bar**: Contains a `TextField` for text prompts and a `Button` that toggles `AudioRecorder` state via `store.toggleRecording()` [iOS/LeapAudioDemo/LeapAudioDemo/Views/AudioDemoView.swift:61-99]().
- **Status Indicator**: Displays model loading progress, downloading percentages, and inference status (e.g., "Streaming audio...") [iOS/LeapAudioDemo/LeapAudioDemo/Views/AudioDemoView.swift:54-59]().

Sources: [iOS/LeapAudioDemo/LeapAudioDemo/Views/AudioDemoView.swift:1-108](), [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:126-128]()

---

# Page: RecipeGenerator — iOS Structured Output Example

# RecipeGenerator — iOS Structured Output Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift](iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift)
- [iOS/LeapSloganExample/LeapSloganExample/SloganGeneratable.swift](iOS/LeapSloganExample/LeapSloganExample/SloganGeneratable.swift)
- [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift](iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift)
- [iOS/RecipeGenerator/.gitignore](iOS/RecipeGenerator/.gitignore)
- [iOS/RecipeGenerator/README.md](iOS/RecipeGenerator/README.md)
- [iOS/RecipeGenerator/RecipeGenerator/Assets.xcassets/AccentColor.colorset/Contents.json](iOS/RecipeGenerator/RecipeGenerator/Assets.xcassets/AccentColor.colorset/Contents.json)
- [iOS/RecipeGenerator/RecipeGenerator/Assets.xcassets/AppIcon.appiconset/Contents.json](iOS/RecipeGenerator/RecipeGenerator/Assets.xcassets/AppIcon.appiconset/Contents.json)
- [iOS/RecipeGenerator/RecipeGenerator/Assets.xcassets/Contents.json](iOS/RecipeGenerator/RecipeGenerator/Assets.xcassets/Contents.json)
- [iOS/RecipeGenerator/RecipeGenerator/ContentView.swift](iOS/RecipeGenerator/RecipeGenerator/ContentView.swift)
- [iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift](iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift)
- [iOS/RecipeGenerator/RecipeGenerator/Models/Recipe.swift](iOS/RecipeGenerator/RecipeGenerator/Models/Recipe.swift)
- [iOS/RecipeGenerator/RecipeGenerator/RecipeGeneratorApp.swift](iOS/RecipeGenerator/RecipeGenerator/RecipeGeneratorApp.swift)

</details>



The **RecipeGenerator** example demonstrates how to use the LeapSDK to perform **constrained generation**, forcing the model to output structured JSON data that adheres to a specific schema. This ensures that the application can reliably parse the model's response into native Swift types (e.g., a `Recipe` struct) for UI rendering without the risk of unpredictable text formatting [iOS/RecipeGenerator/README.md:4-5]().

## Architectural Overview

The application follows the MVVM (Model-View-ViewModel) pattern, utilizing SwiftUI for the interface and an `ObservableObject` to manage the model lifecycle and inference pipeline [iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift:4-5]().

### Data Flow: Natural Language to Structured Type

The following diagram illustrates how a user request is transformed from a natural language prompt into a structured `Recipe` object through the LeapSDK pipeline.

**Inference and Decoding Pipeline**
```mermaid
graph TD
    subgraph "UserSpace"
        A["ContentView"] -- "generateRecipe()" --> B["GeneratorViewModel"]
    end

    subgraph "LeapSDKPipeline"
        B -- "Leap.shared.load()" --> C["ModelRunner"]
        C -- "Conversation(modelRunner:history:)" --> D["Conversation"]
        D -- "generateResponse(message:)" --> E["InferenceEngine"]
        E -- "JSON Stream" --> F["JSONDecoder"]
    end

    subgraph "EntitySpace"
        F -- "decode(Recipe.self)" --> G["RecipeStruct"]
        G -- "@Published" --> B
        B -- "UI Binding" --> A
    end
```
Sources: [iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift:27-40](), [iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift:66-74](), [iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift:99-102](), [iOS/RecipeGenerator/RecipeGenerator/Models/Recipe.swift:4-10]()

## Implementation Details

### The Recipe Model
The `Recipe` struct defines the expected structure of the JSON output. It conforms to `Codable` to facilitate automatic decoding from the model's response [iOS/RecipeGenerator/RecipeGenerator/Models/Recipe.swift:4-10]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `name` | `String` | The title of the dish. |
| `cookingTime` | `Int` | Time required in minutes. |
| `isVegetarian` | `Bool` | Dietary flag. |
| `ingredients` | `[String]` | List of required items. |
| `directions` | `[String]` | Step-by-step instructions. |

Sources: [iOS/RecipeGenerator/RecipeGenerator/Models/Recipe.swift:4-10]()

### Structured Output Configuration
The SDK supports strict schema enforcement through two primary methods:

1.  **Manual JSON Parsing**: As seen in this example's `GeneratorViewModel`, the model is prompted to return JSON, and the resulting string is extracted and parsed using `JSONDecoder` [iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift:72-102]().
2.  **`@Generatable` Macro**: As seen in the related `LeapSloganExample`, the `@Generatable` macro can be applied to a struct to automatically generate a JSON schema constraint for the `GenerationOptions.jsonSchemaConstraint` property [iOS/LeapSloganExample/LeapSloganExample/SloganGeneratable.swift:6-25](), [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift:122-123]().

### ViewModel Logic (`GeneratorViewModel`)
The `GeneratorViewModel` manages the state of the model and the generation process.

*   **Model Loading**: It uses `Leap.shared.load` with a specific model name (`LFM2-350M`) and quantization (`Q4_0`). This model is chosen for its small footprint and speed on mobile devices [iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift:14-15](), [iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift:27-30]().
*   **Progress Tracking**: A closure passed to `Leap.shared.load` updates `downloadProgress`, which is then reflected in the UI via a `ProgressView` [iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift:30-40]().
*   **Inference**: The `generateRecipe()` function initializes a `Conversation` with a system prompt instructing the model to act as a cooking assistant and output JSON [iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift:62-66](). It iterates over the `MessageResponse` stream to accumulate the JSON string [iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift:74-92]().

Sources: [iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift:14-40](), [iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift:62-92]()

## UI Components (`ContentView`)

The UI dynamically transitions through three states based on the `GeneratorViewModel` properties:

1.  **Loading State**: Displays a linear `ProgressView` and the current download percentage when `isModelLoading` is true [iOS/RecipeGenerator/RecipeGenerator/ContentView.swift:15-28]().
2.  **Idle/Action State**: Shows a "Generate a new recipe" button that triggers the setup and generation sequence [iOS/RecipeGenerator/RecipeGenerator/ContentView.swift:32-45]().
3.  **Result State**: Once `viewModel.recipe` is populated, a `ScrollView` renders the ingredients list and numbered directions using `ForEach` loops [iOS/RecipeGenerator/RecipeGenerator/ContentView.swift:53-87]().

**Component Hierarchy**
```mermaid
graph TD
    A["ContentView (VStack)"] --> B["Status Text"]
    A --> C{"State Switch"}
    C -- "isModelLoading == true" --> D["ProgressView (Linear)"]
    C -- "isGenerating == true" --> E["ProgressView (Indeterminate)"]
    C -- "Default" --> F["Generate Button"]
    
    A --> G{"Recipe Result"}
    G -- "if let recipe" --> H["ScrollView"]
    H --> I["Recipe Metadata (Name, Time, Veg)"]
    H --> J["Ingredients Section (ForEach)"]
    H --> K["Directions Section (ForEach)"]
```
Sources: [iOS/RecipeGenerator/RecipeGenerator/ContentView.swift:8-90]()

## Fallback Mechanism
If the model fails to produce valid JSON or if parsing fails, the `GeneratorViewModel` includes a fallback mechanism that provides a mock "Garlic Butter Shrimp" recipe to ensure the UI remains functional [iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift:110-121]().

Sources: [iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift:110-121]()

---

# Page: LeapVoiceAssistantDemo — iOS Voice Assistant

# LeapVoiceAssistantDemo — iOS Voice Assistant

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/RecipeGenerator/README.md](Android/RecipeGenerator/README.md)
- [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift](iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift)
- [iOS/LeapAudioDemo/project.yml](iOS/LeapAudioDemo/project.yml)
- [iOS/LeapChatExample/LeapChatExample/ChatStore.swift](iOS/LeapChatExample/LeapChatExample/ChatStore.swift)
- [iOS/LeapChatExample/project.yml](iOS/LeapChatExample/project.yml)
- [iOS/LeapSloganExample/LeapSloganExample/SloganGeneratable.swift](iOS/LeapSloganExample/LeapSloganExample/SloganGeneratable.swift)
- [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift](iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift)
- [iOS/LeapSloganExample/project.yml](iOS/LeapSloganExample/project.yml)
- [iOS/LeapVLMExample/project.yml](iOS/LeapVLMExample/project.yml)
- [iOS/README.md](iOS/README.md)
- [iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift](iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift)
- [iOS/RecipeGenerator/project.yml](iOS/RecipeGenerator/project.yml)

</details>



The **LeapVoiceAssistantDemo** for iOS demonstrates a real-time, push-to-talk voice assistant interface using the `LeapUi.xcframework`. It integrates low-latency audio capture and playback with the `LFM2.5-Audio-1.5B` model to provide a seamless speech-to-speech experience.

## System Architecture

The application is built around the `VoiceAssistantWidget`, a specialized UI component provided by the Leap UI SDK. This widget is bridged into SwiftUI and connected to a dedicated audio pipeline and state management layer.

### Component Interaction Diagram
This diagram illustrates the relationship between the UI components, the state holder, and the underlying LeapSDK entities.

```mermaid
graph TD
    subgraph "SwiftUI Layer"
        View["ContentView"]
        Representable["VoiceAssistantWidgetRepresentable"]
    end

    subgraph "State & Logic Layer"
        Holder["VoiceAssistantStateHolder"]
        VM["DemoViewModel"]
    end

    subgraph "LeapSDK & UI Entities"
        Widget["VoiceAssistantWidget (LeapUi)"]
        Runner["ModelRunner (LFM2.5-Audio-1.5B)"]
        Conv["Conversation"]
    end

    subgraph "Audio Hardware"
        Mic["AVAudioEngine (Input)"]
        Spk["AVAudioPlayerNode (Output)"]
    end

    View --> Representable
    Representable --> Widget
    Widget -- "updates" --> Holder
    Holder -- "notifies" --> VM
    VM -- "manages" --> Runner
    VM -- "interacts" --> Conv
    VM -- "drives" --> Mic
    VM -- "drives" --> Spk
```
Sources: [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:21-41](), [iOS/README.md:63-71]()

## Implementation Details

### Model Loading and Configuration
The demo utilizes the `LFM2.5-Audio-1.5B` model, which is optimized for interleaved text and audio input/output. The model is loaded via `Leap.shared.load` with specific options for mobile deployment.

*   **Quantization**: `Q4_0` is used to balance inference speed and memory footprint [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:23-23]().
*   **Context Size**: Set to `1024` to minimize peak memory usage on iOS devices [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:56-56]().
*   **System Prompt**: The conversation is initialized with a system instruction to "Respond with interleaved text and audio" [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:74-74]().

### Audio Pipeline
The audio system is managed by two primary classes: `AudioRecorder` and `AudioPlaybackManager`.

| Class | Responsibility | Implementation Detail |
| :--- | :--- | :--- |
| `AudioRecorder` | Captures 16kHz PCM Float samples | Uses `AVFoundation` to access the microphone [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:34-34](). |
| `AudioPlaybackManager` | Handles streaming audio samples | Uses `AVAudioEngine` and `AVAudioPlayerNode` for low-latency playback [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:33-33](). |

### Voice Assistant State Bridge
To synchronize the `VoiceAssistantWidget` (from `LeapUi.xcframework`) with the SwiftUI lifecycle, the demo uses a `VoiceAssistantStateHolder`. This class acts as an `@Observable` bridge, tracking interaction states like `isRecording`, `isGenerating`, and real-time amplitude for the visualizer.

### Interaction Flow: Push-to-Talk
1.  **Trigger**: User interacts with the `VoiceAssistantWidget`.
2.  **Capture**: `AudioRecorder` starts via `recorder.start()` [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:111-111]().
3.  **Stop**: On release, `recorder.stop()` is called and samples are extracted via `recorder.capture()` [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:102-104]().
4.  **Inference**: Samples are wrapped in `ChatMessageContent.fromFloatSamples` and sent to `conversation.generateResponse` [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:136-171]().
5.  **Streaming**: As `MessageResponse.audioSample` events arrive, they are enqueued into the `playbackManager` for immediate playback [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:199-201]().

Sources: [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:100-153](), [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:193-207]()

## Data Flow: Audio Inference
This diagram bridges the Natural Language interaction to the specific Code Entities responsible for processing the audio stream.

```mermaid
sequenceDiagram
    participant User
    participant AR["AudioRecorder"]
    participant VM["AudioDemoStore"]
    participant SDK["LeapSDK (Conversation)"]
    participant PM["AudioPlaybackManager"]

    User->>AR: Speech Input
    AR->>VM: samples: [Float]
    VM->>SDK: generateResponse(ChatMessageContent.audio)
    loop Streaming Response
        SDK->>VM: MessageResponse.audioSample
        VM->>PM: enqueue(samples)
        PM->>User: Audio Playback
        SDK->>VM: MessageResponse.chunk (Text)
        VM->>User: Update UI Text
    end
    SDK->>VM: MessageResponse.complete
```
Sources: [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:171-207](), [iOS/README.md:142-154]()

## Configuration and Requirements

### Info.plist Requirements
The application requires specific keys in the `Info.plist` (or defined in `project.yml`) to function correctly on iOS:
*   **NSMicrophoneUsageDescription**: Required for microphone access ("Audio input is used to capture prompts") [iOS/LeapAudioDemo/project.yml:50-50]().
*   **UIBackgroundModes**: Set to `audio` to allow the assistant to continue processing/playing when the app is backgrounded [iOS/LeapAudioDemo/project.yml:51-51]().
*   **CADisableMinimumFrameDurationOnPhone**: Often enabled for smoother visualizer animations in the `VoiceAssistantWidget`.

### Build Configuration
The project uses `XcodeGen` and requires specific linker flags to include the inference engine backends:
*   **OTHER_LDFLAGS**: `$(inherited) -L$(BUILT_PRODUCTS_DIR)/LeapSDK.framework/Frameworks -linference_engine -linference_engine_llamacpp_backend` [iOS/LeapAudioDemo/project.yml:55-55]().
*   **LD_RUNPATH_SEARCH_PATHS**: Configured to find the nested `.dylib` files within the `LeapSDK.framework` [iOS/LeapAudioDemo/project.yml:56-56]().

Sources: [iOS/LeapAudioDemo/project.yml:42-56](), [iOS/README.md:224-229]()

---

# Page: LeapVLMExample — iOS Vision-Language Model

# LeapVLMExample — iOS Vision-Language Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/RecipeGenerator/README.md](Android/RecipeGenerator/README.md)
- [iOS/LeapAudioDemo/project.yml](iOS/LeapAudioDemo/project.yml)
- [iOS/LeapChatExample/LeapChatExample/ChatStore.swift](iOS/LeapChatExample/LeapChatExample/ChatStore.swift)
- [iOS/LeapChatExample/project.yml](iOS/LeapChatExample/project.yml)
- [iOS/LeapSloganExample/project.yml](iOS/LeapSloganExample/project.yml)
- [iOS/LeapVLMExample/LeapVLMExample/VLMStore.swift](iOS/LeapVLMExample/LeapVLMExample/VLMStore.swift)
- [iOS/LeapVLMExample/project.yml](iOS/LeapVLMExample/project.yml)
- [iOS/README.md](iOS/README.md)
- [iOS/RecipeGenerator/project.yml](iOS/RecipeGenerator/project.yml)
- [macOS/LeapVLMExample/LeapVLMExample/VLMStore.swift](macOS/LeapVLMExample/LeapVLMExample/VLMStore.swift)

</details>



The `LeapVLMExample` demonstrates the integration of Vision-Language Models (VLM) on iOS using the LeapSDK. It showcases how to load a multimodal model, process image data from the device, and perform streaming inference to generate natural language descriptions of visual content [iOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:6-10]().

## Architecture and State Management

The example follows the `@Observable` store pattern common across iOS examples in this repository. The `VLMStore` class manages the lifecycle of the model, the state of the UI (loading, generating, results), and the interaction with the underlying `ModelRunner` [iOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:5-15]().

### VLM System Flow
This diagram illustrates the transition from the UI-driven "Natural Language Space" to the "Code Entity Space" where image processing and SDK calls occur.

**VLM Data Flow: Image to Description**
```mermaid
graph TD
    subgraph "Natural Language Space (User Interface)"
        UI["ContentView"]
        BTN["'Describe Image' Button"]
        STATUS["Status: 'Generating...'"]
        RESULT["Generated Text View"]
    end

    subgraph "Code Entity Space (VLMStore & LeapSDK)"
        STORE["VLMStore"]
        ASSET["Asset: 'pug'"]
        RESIZE["resizedJPEGData()"]
        CONTENT["ChatMessageContent.Image"]
        RUNNER["ModelRunner (LFM2.5-VL-1.6B)"]
        CONV["Conversation"]
        STREAM["AsyncThrowingStream"]
    end

    UI --> BTN
    BTN -->|calls| STORE
    STORE -->|loads| ASSET
    ASSET --> RESIZE
    RESIZE -->|JPEG Data| CONTENT
    CONTENT -->|ChatMessage| CONV
    RUNNER -->|createConversation| CONV
    CONV -->|generateResponse| STREAM
    STREAM -->|yields chunks| STORE
    STORE -->|updates generatedText| RESULT
    STORE -->|updates status| STATUS
```
**Sources:** [iOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:47-86](), [iOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:88-97]()

## Model Loading and Initialization

The example targets the **LFM2.5-VL-1.6B** model with **Q4_0** quantization [iOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:12-13](). The loading process uses `Leap.shared.load`, which handles manifest resolution and automatic downloading if the model is not present in the local cache [iOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:24-36]().

| Property | Value |
| :--- | :--- |
| **Model Name** | `LFM2.5-VL-1.6B` |
| **Quantization** | `Q4_0` |
| **SDK Dependency** | `LeapModelDownloader` |
| **Context Size** | 4096 (standard for mobile VLM) |

**Sources:** [iOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:12-13](), [iOS/LeapVLMExample/project.yml:31-32](), [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:33-38]()

## Multimodal Input Pipeline

The core of the VLM functionality is the conversion of platform-specific image objects into `ChatMessageContent` that the `ModelRunner` can process.

### Image Processing
Images are resized to fit within a `512x512` bounding box to optimize memory usage and inference speed on mobile hardware [iOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:50](). The `resizedJPEGData` function uses `UIGraphicsImageRenderer` to perform the scaling and returns a JPEG-compressed `Data` object [iOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:88-97]().

### Multimodal Message Construction
A multimodal prompt is constructed by combining image data and text instructions into an array of `ChatMessageContent` [iOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:60-66]().

**Entity Association: Multimodal Input**
```mermaid
graph LR
    subgraph "Code Entities"
        UIIMG["UIImage"]
        DATA["Data (JPEG)"]
        IMG_CONT["ChatMessageContent.Image"]
        TXT_CONT["ChatMessageContent.text"]
        MSG["ChatMessage"]
    end

    UIIMG -->|resizedJPEGData| DATA
    DATA -->|fromJPEGData| IMG_CONT
    IMG_CONT -->|array element 0| MSG
    TXT_CONT -->|array element 1| MSG
    MSG -->|input to| CONV["conversation.generateResponse"]
```
**Sources:** [iOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:60-70](), [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:92-103]()

## Streaming Inference

The `VLMStore` handles the streaming response from the `Conversation` object. It iterates over an `AsyncThrowingStream` of `MessageResponse` chunks, appending text to the `generatedText` property as it arrives [iOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:70-80]().

1.  **Start Generation**: Sets `isGenerating = true` and clears previous output [iOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:55-57]().
2.  **Handle Chunks**: Uses `onEnum(of: resp)` to extract `.chunk` data [iOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:71-73]().
3.  **Completion**: Detects the `.complete` case to reset the UI state [iOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:74-76]().
4.  **Error Handling**: Catches exceptions during the stream and displays the localized error description to the user [iOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:81-85]().

**Sources:** [iOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:70-86]()

## Project Configuration

The project is managed via XcodeGen and requires specific linker flags to include the inference engine's dynamic libraries.

### Linker Settings
In `project.yml`, the `OTHER_LDFLAGS` and `LD_RUNPATH_SEARCH_PATHS` must be configured to point to the `LeapSDK.framework` internal frameworks [iOS/LeapVLMExample/project.yml:45-46]().

### Post-Build Signing
Because the SDK includes nested `.dylib` files, a post-build script is required to sign these binaries with the developer's identity to ensure they can be loaded on physical iOS devices [iOS/LeapVLMExample/project.yml:52-63]().

**Sources:** [iOS/LeapVLMExample/project.yml:45-63](), [iOS/README.md:226-228]()

---

# Page: macOS Examples

# macOS Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iOS/LeapVLMExample/LeapVLMExample/VLMStore.swift](iOS/LeapVLMExample/LeapVLMExample/VLMStore.swift)
- [macOS/LeapVLMExample/LeapVLMExample/VLMStore.swift](macOS/LeapVLMExample/LeapVLMExample/VLMStore.swift)
- [macOS/LeapVLMExample/project.yml](macOS/LeapVLMExample/project.yml)

</details>



The LeapSDK examples for macOS provide a starting point for integrating on-device AI into desktop applications. These examples leverage the same underlying `LeapSDK` used in iOS development but are tailored for the macOS environment, specifically regarding hardware access, image handling via AppKit, and project configuration via `XcodeGen`.

### High-Level Architecture

The macOS examples share a common structure with the iOS counterparts, utilizing the `@Observable` pattern for state management and `SwiftUI` for the user interface. However, they differ in how they handle platform-specific resources like images (`NSImage` vs `UIImage`) and system permissions.

**System Mapping: macOS Application Structure**

```mermaid
graph TD
    subgraph "Natural Language Space"
        "App State Management"
        "Project Configuration"
        "Image Processing"
        "Hardware Access"
    end

    subgraph "Code Entity Space"
        "App State Management" --> "VLMStore"["VLMStore.swift"]
        "Project Configuration" --> "XcodeGen"["project.yml"]
        "Image Processing" --> "AppKitUtils"["NSBitmapImageRep / NSImage"]
        "Hardware Access" --> "Permissions"["NSMicrophoneUsageDescription"]
    end

    "VLMStore" --> "LeapSDK"["Leap.shared.load()"]
    "XcodeGen" --> "BuildSettings"["ENABLE_APP_SANDBOX: NO"]
```

**Sources:** [macOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:5-15](), [macOS/LeapVLMExample/project.yml:24-43]()

---

### Project Configuration and Setup

Unlike standard Xcode projects, the macOS examples use `XcodeGen` to generate `.xcodeproj` files from a `project.yml` specification. This ensures consistency and simplifies dependency management.

| Feature | macOS Configuration |
| :--- | :--- |
| **Deployment Target** | macOS 15.0 [macOS/LeapVLMExample/project.yml:7-7]() |
| **Code Signing** | `CODE_SIGN_IDENTITY: "-"` (Ad-hoc/Local) [macOS/LeapVLMExample/project.yml:42-42]() |
| **Sandbox** | `ENABLE_APP_SANDBOX: NO` (Typically disabled for local model access) [macOS/LeapVLMExample/project.yml:43-43]() |
| **Dependencies** | `LeapSDK` via Swift Package Manager [macOS/LeapVLMExample/project.yml:18-21]() |

**Sources:** [macOS/LeapVLMExample/project.yml:1-53]()

---

### Key Differences from iOS

While the core logic remains identical, the implementation details diverge where the underlying system frameworks differ:

1.  **Image Handling**: macOS uses `AppKit` (`NSImage`) instead of `UIKit` (`UIImage`). Converting images for Vision-Language Models (VLM) requires `NSBitmapImageRep` to generate JPEG data [macOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:88-108]().
2.  **Audio Pipeline**: The macOS voice assistant utilizes `AVAudioEngine` and `AVAudioPlayerNode` within an AppKit-compatible lifecycle, often requiring `NSViewControllerRepresentable` to bridge SwiftUI and the SDK's UI components.
3.  **Permissions**: macOS requires specific `Info.plist` keys for microphone and camera access, similar to iOS, but managed within the macOS security model.

**Code Comparison: Image Resizing Logic**

| Platform | Framework | Logic Implementation |
| :--- | :--- | :--- |
| **iOS** | `UIKit` | Uses `UIGraphicsImageRenderer` [iOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:94-96]() |
| **macOS** | `AppKit` | Uses `lockFocus()` on `NSImage` and `NSBitmapImageRep` [macOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:95-104]() |

---

### Example Applications

#### [LeapVLMExample — macOS Vision-Language Model](#5.1)
Demonstrates how to use the `LFM2.5-VL-1.6B` model to describe images on macOS. It highlights the use of `ChatMessageContent.Image.fromJPEGData` and the specific `AppKit` workflows for preparing image buffers for the model.

For details, see [LeapVLMExample — macOS Vision-Language Model](#5.1).

**Sources:** [macOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:12-13](), [macOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:60-66]()

#### [LeapVoiceAssistantDemo — macOS Voice Assistant](#5.2)
Showcases a real-time voice interaction interface. This example integrates the `VoiceAssistantWidget` from the `LeapUi` framework, managing an `AudioPipeline` for low-latency voice capture and synthesis.

For details, see [LeapVoiceAssistantDemo — macOS Voice Assistant](#5.2).

---

### SDK Integration Pattern

All macOS examples follow a standard lifecycle for interacting with the `LeapSDK`:

```mermaid
sequenceDiagram
    participant UI as SwiftUI View
    participant Store as VLMStore / DemoViewModel
    participant SDK as LeapSDK (Core)

    UI->>Store: setupModel()
    Store->>SDK: Leap.shared.load(model, quantization)
    SDK-->>Store: return ModelRunner
    UI->>Store: describeImage() / startVoice()
    Store->>SDK: createConversation()
    Store->>SDK: generateResponse(message)
    SDK-->>Store: Stream [ChatMessageResponse]
    Store->>UI: Update generatedText / State
```

**Sources:** [macOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:18-44](), [macOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:68-80]()

---

# Page: LeapVLMExample — macOS Vision-Language Model

# LeapVLMExample — macOS Vision-Language Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iOS/LeapVLMExample/LeapVLMExample/VLMStore.swift](iOS/LeapVLMExample/LeapVLMExample/VLMStore.swift)
- [macOS/LeapVLMExample/LeapVLMExample/VLMStore.swift](macOS/LeapVLMExample/LeapVLMExample/VLMStore.swift)
- [macOS/LeapVLMExample/project.yml](macOS/LeapVLMExample/project.yml)

</details>



The `LeapVLMExample` for macOS demonstrates the integration of a Vision-Language Model (VLM) using the LeapSDK within an AppKit-based environment. It leverages the `LFM2.5-VL-1.6B` model to perform multimodal inference, specifically generating text descriptions from image inputs. While the business logic mirrors the iOS implementation, the macOS version is tailored for desktop requirements, including specific build settings and AppKit image handling.

## Project Configuration

The macOS implementation requires a specific environment setup defined in the XcodeGen configuration. It targets modern macOS features while relaxing certain security constraints typical of sandbox environments to facilitate local development and model access.

| Setting | Value | Description |
| :--- | :--- | :--- |
| **Deployment Target** | macOS 15.0 | Required for modern Swift concurrency and Observation support `[macOS/LeapVLMExample/project.yml:7-7]()`. |
| **Code Signing** | `-` | Ad-hoc signing used for local development `[macOS/LeapVLMExample/project.yml:42-42]()`. |
| **App Sandbox** | `NO` | Disabled to simplify local file access for model storage `[macOS/LeapVLMExample/project.yml:43-43]()`. |
| **Dependencies** | `LeapModelDownloader` | Includes the SDK component responsible for fetching model weights `[macOS/LeapVLMExample/project.yml:31-32]()`. |

Sources: `[macOS/LeapVLMExample/project.yml:1-53]()`

## Architecture and Data Flow

The example follows the Observable pattern using the `VLMStore` class to manage the lifecycle of the model and the state of the UI.

### VLM Multimodal Pipeline

The following diagram illustrates how the `VLMStore` bridges the AppKit `NSImage` data into the LeapSDK's multimodal conversation space.

**Diagram: Image to Text Inference Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'Describe this image.'"]
        ModelOutput["Generated Text Description"]
    end

    subgraph "Code Entity Space: VLMStore"
        Asset["NSImage(named: 'pug')"]
        Resizer["resizedJPEGData(forAsset:maxSize:)"]
        JPEG["Data (JPEG)"]
        MsgContent["ChatMessageContent.Image.fromJPEGData"]
        Runner["ModelRunner (LFM2.5-VL-1.6B)"]
        Conv["Conversation.generateResponse"]
    end

    Asset --> Resizer
    Resizer --> JPEG
    JPEG --> MsgContent
    MsgContent --> Conv
    UserPrompt --> Conv
    Conv --> ModelOutput
```
Sources: `[macOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:47-86]()`

## Implementation Details

### Model Management
The `VLMStore` handles the asynchronous loading of the `LFM2.5-VL-1.6B` model with `Q4_0` quantization `[macOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:12-13]()`. The `setupModel` function uses `Leap.shared.load` to initialize the `ModelRunner`, providing progress updates to the UI as the model weights are downloaded and loaded into memory `[macOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:18-44]()`.

### Platform-Specific Image Handling
A key difference from the iOS version is the use of `AppKit` (NSImage) instead of `UIKit` (UIImage). The `resizedJPEGData` function performs the following steps to prepare images for the model:

1.  **Scaling**: Calculates a scaling ratio to fit the image within a 512x512 bounding box `[macOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:91-93]()`.
2.  **Drawing**: Uses `lockFocus()` and `draw(in:from:operation:fraction:)` on a new `NSImage` to perform the resize operation `[macOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:96-100]()`.
3.  **Conversion**: Converts the `tiffRepresentation` of the resized image into a `NSBitmapImageRep` `[macOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:102-103]()`.
4.  **Encoding**: Exports the bitmap as JPEG data with a 0.9 compression factor for SDK consumption `[macOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:104-107]()`.

### Inference Execution
The `describeImage` function constructs a `ChatMessage` containing both the image data and a text prompt `[macOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:60-66]()`. It iterates over the `AsyncThrowingStream` returned by `conversation.generateResponse`, appending text chunks to the `generatedText` property as they arrive `[macOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:70-80]()`.

**Diagram: Class Relationships and SDK Integration**
```mermaid
classDiagram
    class VLMStore {
        +status: String
        +isModelReady: Bool
        +generatedText: String
        +setupModel()
        +describeImage()
        -resizedJPEGData()
    }
    class ModelRunner {
        <<interface>>
        +createConversation()
    }
    class Conversation {
        +generateResponse(message: ChatMessage)
    }
    class ChatMessage {
        +role: Role
        +content: List~ChatMessageContent~
    }

    VLMStore --> ModelRunner : holds
    ModelRunner --> Conversation : creates
    Conversation ..> ChatMessage : processes
    VLMStore ..> ChatMessage : constructs
```
Sources: `[macOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:5-109]()`

## Comparison: macOS vs iOS Implementation

The macOS `VLMStore` is architecturally identical to the iOS `VLMStore`, but differs in its image processing utility:

| Feature | iOS Implementation | macOS Implementation |
| :--- | :--- | :--- |
| **Image Class** | `UIImage` `[iOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:89-89]()` | `NSImage` `[macOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:89-89]()` |
| **Resizing Tool** | `UIGraphicsImageRenderer` `[iOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:94-94]()` | `lockFocus` / `NSBitmapImageRep` `[macOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:96-103]()` |
| **JPEG Export** | `resizedImage.jpegData` `[iOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:96-96]()` | `bitmap.representation(using: .jpeg, ...)` `[macOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:104-104]()` |

Sources: `[iOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:88-97]()`, `[macOS/LeapVLMExample/LeapVLMExample/VLMStore.swift:88-108]()`

---

# Page: LeapVoiceAssistantDemo — macOS Voice Assistant

# LeapVoiceAssistantDemo — macOS Voice Assistant

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift](iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift)
- [iOS/LeapSloganExample/LeapSloganExample/SloganGeneratable.swift](iOS/LeapSloganExample/LeapSloganExample/SloganGeneratable.swift)
- [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift](iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift)
- [iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift](iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift)
- [macOS/LeapVLMExample/project.yml](macOS/LeapVLMExample/project.yml)

</details>



The **LeapVoiceAssistantDemo** for macOS demonstrates a real-time, voice-first interaction model using the LeapSDK. It leverages the `LeapUi.xcframework` to provide a standardized "Voice Assistant" widget while managing complex audio pipelines and local model inference on macOS. Unlike standard chat examples, this demo focuses on low-latency streaming and interleaved audio/text responses.

## Implementation Overview

The macOS implementation mirrors the logic of the iOS version but is adapted for the AppKit environment. The core of the application is a SwiftUI view that embeds a specialized `NSViewController` from the Leap UI framework.

### Data Flow and Interaction

The system operates on a continuous loop of amplitude tracking and state management.

1.  **Model Loading**: The `DemoViewModel` initiates model loading via `Leap.shared.load`.
2.  **Audio Pipeline**: `AVAudioEngine` captures microphone input and `AVAudioPlayerNode` handles the playback of generated audio samples.
3.  **Visual Feedback**: The `VoiceAssistantWidget` receives amplitude updates from the `DemoViewModel` to animate the voice wave.
4.  **Inference**: User speech is processed, and the model streams back `MessageResponse` events (chunks for text and `audioSample` for playback).

### System Architecture Diagram

"Natural Language Space" to "Code Entity Space" Mapping:

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Voice Interface"]
        B["Local AI Model"]
        C["Microphone Input"]
        D["Speaker Output"]
    end

    subgraph "Code Entity Space (macOS)"
        E["VoiceAssistantWidget"]
        F["Leap.shared.load()"]
        G["AudioPipeline (AVAudioEngine)"]
        H["AVAudioPlayerNode"]
        I["DemoViewModel"]
    end

    A <--> E
    B <--> F
    C <--> G
    D <--> H
    I -->|Manages| F
    I -->|Feeds Amplitude| E
    G -->|Samples| I
```

**Sources:** [macOS/LeapVoiceAssistantDemo/LeapVoiceAssistantDemo/DemoViewModel.swift:1-50](), [macOS/LeapVoiceAssistantDemo/LeapVoiceAssistantDemo/AudioPipeline.swift:1-30]()

---

## Key Components

### DemoViewModel
The `DemoViewModel` acts as the central coordinator. It handles the lifecycle of the `ModelRunner` and `Conversation` objects.

*   **Model Loading**: Uses `Leap.shared.load` with `LFM2.5-Audio-1.5B` to support native audio input/output [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:22-68]().
*   **Amplitude Tick**: Periodically calculates the volume levels from the `AudioPipeline` to update the `VoiceAssistantWidget` UI.
*   **State Management**: Tracks `isModelLoading`, `isGenerating`, and `isRecording` to update the view state.

### AudioPipeline
The `AudioPipeline` encapsulates the macOS audio stack:
*   **AVAudioEngine**: The engine used for both recording and playback.
*   **AVAudioPlayerNode**: Specifically used for streaming `audioSample` events received from the `MessageResponse` stream [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:199-201]().
*   **PCM Format**: Operates at 16 kHz PCM float to match the requirements of the Leap audio models.

### VoiceAssistantWidget (via NSViewControllerRepresentable)
Because the `VoiceAssistantNSViewController` is provided as a binary XCFramework component in `LeapUi.xcframework`, it is integrated into SwiftUI using `NSViewControllerRepresentable`.

| Feature | Implementation |
| :--- | :--- |
| **View Controller** | `VoiceAssistantNSViewController` |
| **Representable** | `VoiceAssistantWidget` (SwiftUI Wrapper) |
| **Communication** | Via `VoiceAssistantStateHolder` or direct property binding |

**Sources:** [macOS/LeapVoiceAssistantDemo/LeapVoiceAssistantDemo/DemoViewModel.swift:10-40](), [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:33-36]()

---

## Inference and Response Handling

The demo uses the `generateResponse` API which returns an `AsyncThrowingStream` of `MessageResponse` objects. The macOS demo specifically handles interleaved data.

```mermaid
sequenceDiagram
    participant U as User (Voice)
    participant VM as DemoViewModel
    participant SDK as LeapSDK (Conversation)
    participant AP as AudioPipeline

    U->>AP: Speak
    AP->>VM: PCM Float Samples
    VM->>SDK: generateResponse(message: .fromFloatSamples)
    SDK-->>VM: MessageResponse.chunk (Text)
    VM->>U: Display Text
    SDK-->>VM: MessageResponse.audioSample (PCM)
    VM->>AP: enqueue(samples)
    AP->>U: Play Audio
```

**Sources:** [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:130-153](), [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:171-207]()

---

## macOS Configuration and Permissions

The macOS version has specific configuration requirements in the `project.yml` (XcodeGen) and `Info.plist` to allow local inference and hardware access.

### Microphone Access
The application must declare microphone usage. Without this, the `AVAudioEngine` will fail to initialize the input bus.
*   **Key**: `NSMicrophoneUsageDescription`
*   **Value**: "This app requires microphone access to interact with the AI assistant via voice."

### Sandbox and Signing
For development and local model access, the demo often disables the App Sandbox to simplify file system access to model manifests.
*   **CODE_SIGN_IDENTITY**: Set to `"-"` (Ad-hoc signing) [macOS/LeapVLMExample/project.yml:42]().
*   **ENABLE_APP_SANDBOX**: Set to `NO` to allow the SDK to read downloaded models from arbitrary local paths [macOS/LeapVLMExample/project.yml:43]().

### Deployment Target
The macOS examples target **macOS 15.0** or later to ensure compatibility with the latest Swift Concurrency features and Metal performance shaders used by the SDK [macOS/LeapVLMExample/project.yml:7]().

**Sources:** [macOS/LeapVLMExample/project.yml:1-50](), [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:110-117]()

---

## Differences from iOS

While the core logic is shared via the `LeapSDK`, the macOS implementation differs in several key areas:

1.  **UI Framework**: Uses `AppKit` (NSView/NSViewController) instead of `UIKit`.
2.  **Representables**: Uses `NSViewControllerRepresentable` instead of `UIViewControllerRepresentable`.
3.  **Image Handling**: (Where applicable) Uses `NSImage` and `NSBitmapImageRep` instead of `UIImage` [macOS/LeapVLMExample/project.yml:28-30]().
4.  **Audio Session**: macOS does not require `AVAudioSession.sharedInstance().setCategory(...)` in the same way iOS does, as audio routing is managed by the system-wide sound preferences.

**Sources:** [macOS/LeapVLMExample/project.yml:24-40](), [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:40-41]()

---

# Page: Web Example: LeapVoiceAssistantDemo

# Web Example: LeapVoiceAssistantDemo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/LeapVoiceAssistantDemo/app/proguard-rules.pro](Android/LeapVoiceAssistantDemo/app/proguard-rules.pro)
- [Web/LeapVoiceAssistantDemo/.gitignore](Web/LeapVoiceAssistantDemo/.gitignore)
- [Web/LeapVoiceAssistantDemo/README.md](Web/LeapVoiceAssistantDemo/README.md)
- [Web/LeapVoiceAssistantDemo/build.gradle.kts](Web/LeapVoiceAssistantDemo/build.gradle.kts)
- [Web/LeapVoiceAssistantDemo/gradle.properties](Web/LeapVoiceAssistantDemo/gradle.properties)
- [Web/LeapVoiceAssistantDemo/gradle/libs.versions.toml](Web/LeapVoiceAssistantDemo/gradle/libs.versions.toml)
- [Web/LeapVoiceAssistantDemo/gradle/wrapper/gradle-wrapper.jar](Web/LeapVoiceAssistantDemo/gradle/wrapper/gradle-wrapper.jar)
- [Web/LeapVoiceAssistantDemo/gradle/wrapper/gradle-wrapper.properties](Web/LeapVoiceAssistantDemo/gradle/wrapper/gradle-wrapper.properties)
- [Web/LeapVoiceAssistantDemo/gradlew](Web/LeapVoiceAssistantDemo/gradlew)
- [Web/LeapVoiceAssistantDemo/gradlew.bat](Web/LeapVoiceAssistantDemo/gradlew.bat)
- [Web/LeapVoiceAssistantDemo/settings.gradle.kts](Web/LeapVoiceAssistantDemo/settings.gradle.kts)
- [Web/LeapVoiceAssistantDemo/src/wasmJsMain/resources/index.html](Web/LeapVoiceAssistantDemo/src/wasmJsMain/resources/index.html)
- [Web/LeapVoiceAssistantDemo/webpack.config.d/inference-engine-copy.js](Web/LeapVoiceAssistantDemo/webpack.config.d/inference-engine-copy.js)

</details>



The `LeapVoiceAssistantDemo` for Web is a Kotlin/Wasm port of the voice assistant experience. It demonstrates how to integrate the LeapSDK into a browser environment using the `wasmJs` target and Jetpack Compose for Web. The demo features the `VoiceAssistantWidget` from the `leap-ui` library, providing a full-screen, interactive AI voice assistant that performs real-time inference directly in the browser.

### System Overview

The application bridges the high-level Compose UI with a low-level WebAssembly inference engine. Because web browsers have strict security requirements for multi-threaded WASM and microphone access, the project includes specific configuration for security headers and binary management.

#### High-Level Architecture
```mermaid
graph TD
    subgraph "Browser Tab (Main Thread)"
        UI["Compose-for-Web UI"] -- "renders" --> VAW["VoiceAssistantWidget"]
        VAW -- "interacts with" --> SDK["LeapSDK (Kotlin/Wasm)"]
        SDK -- "manages" --> AP["AudioPipeline.kt"]
    end

    subgraph "Web Workers"
        IE["inference_engine.wasm"]
        IEW["inference_engine_worker.js"]
    end

    SDK -- "postMessage / SharedArrayBuffer" --> IE
    AP -- "AudioContext / getUserMedia" --> UI
```
**Sources:** [Web/LeapVoiceAssistantDemo/README.md:1-20](), [Web/LeapVoiceAssistantDemo/src/wasmJsMain/resources/index.html:19-24]()

### Key Components

| Component | Responsibility |
| :--- | :--- |
| **`wasmJs` Target** | The Kotlin Multiplatform target that compiles Kotlin code to WebAssembly [build.gradle.kts:10-17](). |
| **`VoiceAssistantWidget`** | A shared UI component from `leap-ui` that handles the visual state of the assistant [README.md:3-6](). |
| **`AudioPipeline.kt`** | Handles browser-specific audio I/O using `getUserMedia` for the microphone and `AudioContext` for playback [README.md:61-61](). |
| **Inference Engine** | A multi-threaded binary suite (`inference_engine.wasm`, `inference_engine.js`, `inference_engine_worker.js`) extracted from the SDK klib [build.gradle.kts:36-55](). |

### Build and Deployment Workflows

The project uses Gradle to manage the complex toolchain required for Kotlin/Wasm, including Node.js, Yarn, and Binaryen.

#### Development Workflow
To run the demo locally, use the `wasmJsBrowserDevelopmentRun` task. This starts a development server at `http://localhost:8080`.
*   **Security:** The server automatically applies COOP/COEP headers via `webpack.config.d/headers.js` to enable `SharedArrayBuffer` [README.md:28-30]().
*   **Proxying:** API requests for model manifests are proxied to `https://leap.liquid.ai` via `webpack.config.d/dev-proxy.js` [README.md:32-33]().

#### Production Workflow
The `wasmJsBrowserDistribution` task generates a static bundle in `build/dist/wasmJs/productionExecutable/`. This bundle is self-contained but requires a web server configured with the correct security headers to function [README.md:38-43]().

### Technical Deep Dives

For detailed information on specific aspects of the web implementation, refer to the following child pages:

#### [Web Build System and Kotlin/Wasm Toolchain](#6.1)
Covers the Gradle configuration, the `extractWasmVendor` task that pulls native binaries from the `.klib` file, and the Webpack scripts used to bundle the application.
*   **See also:** [Web/LeapVoiceAssistantDemo/build.gradle.kts:40-66]()

#### [Web Runtime: Browser Audio and Inference Engine](#6.2)
Details the runtime requirements, including the necessity of HTTPS/localhost for microphone access, the multi-threaded execution model of the inference engine, and the role of `index.html` in bootstrapping the environment.
*   **See also:** [Web/LeapVoiceAssistantDemo/src/wasmJsMain/resources/index.html:20-24](), [Web/LeapVoiceAssistantDemo/README.md:10-14]()

---
**Sources:** 
* [Web/LeapVoiceAssistantDemo/README.md:1-63]()
* [Web/LeapVoiceAssistantDemo/build.gradle.kts:10-66]()
* [Web/LeapVoiceAssistantDemo/src/wasmJsMain/resources/index.html:1-25]()

---

# Page: Web Build System and Kotlin/Wasm Toolchain

# Web Build System and Kotlin/Wasm Toolchain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/LeapVoiceAssistantDemo/app/proguard-rules.pro](Android/LeapVoiceAssistantDemo/app/proguard-rules.pro)
- [Web/LeapVoiceAssistantDemo/.gitignore](Web/LeapVoiceAssistantDemo/.gitignore)
- [Web/LeapVoiceAssistantDemo/README.md](Web/LeapVoiceAssistantDemo/README.md)
- [Web/LeapVoiceAssistantDemo/build.gradle.kts](Web/LeapVoiceAssistantDemo/build.gradle.kts)
- [Web/LeapVoiceAssistantDemo/gradle.properties](Web/LeapVoiceAssistantDemo/gradle.properties)
- [Web/LeapVoiceAssistantDemo/gradle/libs.versions.toml](Web/LeapVoiceAssistantDemo/gradle/libs.versions.toml)
- [Web/LeapVoiceAssistantDemo/gradle/wrapper/gradle-wrapper.jar](Web/LeapVoiceAssistantDemo/gradle/wrapper/gradle-wrapper.jar)
- [Web/LeapVoiceAssistantDemo/gradle/wrapper/gradle-wrapper.properties](Web/LeapVoiceAssistantDemo/gradle/wrapper/gradle-wrapper.properties)
- [Web/LeapVoiceAssistantDemo/gradlew](Web/LeapVoiceAssistantDemo/gradlew)
- [Web/LeapVoiceAssistantDemo/gradlew.bat](Web/LeapVoiceAssistantDemo/gradlew.bat)
- [Web/LeapVoiceAssistantDemo/settings.gradle.kts](Web/LeapVoiceAssistantDemo/settings.gradle.kts)
- [Web/LeapVoiceAssistantDemo/src/wasmJsMain/resources/index.html](Web/LeapVoiceAssistantDemo/src/wasmJsMain/resources/index.html)
- [Web/LeapVoiceAssistantDemo/webpack.config.d/inference-engine-copy.js](Web/LeapVoiceAssistantDemo/webpack.config.d/inference-engine-copy.js)

</details>



The Web build system for the `LeapVoiceAssistantDemo` leverages the Kotlin Multiplatform (KMP) `wasmJs` target to compile Kotlin code into WebAssembly. This system integrates the JetBrains Compose HTML framework with a specialized toolchain for managing the underlying C++ inference engine binaries (`inference_engine.wasm`).

## Toolchain and Repository Configuration

The project uses a specific Gradle configuration to manage the Kotlin/Wasm toolchain, which requires Node.js, Yarn, and Binaryen. Because the Kotlin plugin attempts to manage these dependencies via its own internal Ivy repositories, the project explicitly defines them in `settings.gradle.kts` using `exclusiveContent` filters to prevent resolution conflicts.

### Ivy Repository Setup
The `dependencyResolutionManagement` block is configured with `RepositoriesMode.PREFER_SETTINGS` [Web/LeapVoiceAssistantDemo/settings.gradle.kts:13-13](). This allows the project to override the default toolchain locations for:
*   **Node.js**: Sourced from `https://nodejs.org/dist/` [Web/LeapVoiceAssistantDemo/settings.gradle.kts:29-29]().
*   **Yarn**: Sourced from GitHub releases [Web/LeapVoiceAssistantDemo/settings.gradle.kts:41-41]().
*   **Binaryen**: Sourced from the WebAssembly GitHub organization [Web/LeapVoiceAssistantDemo/settings.gradle.kts:53-53]().

### JVM and Build Performance
Performance tuning for the Wasm compilation (which is memory-intensive) is handled in `gradle.properties`:
*   `org.gradle.jvmargs`: Set to `-Xmx4g` to provide sufficient heap for the Wasm compiler [Web/LeapVoiceAssistantDemo/gradle.properties:1-1]().
*   `org.gradle.parallel` and `org.gradle.caching`: Enabled to speed up multi-module builds and re-builds [Web/LeapVoiceAssistantDemo/gradle.properties:2-3]().

## The Inference Engine Pipeline

The LeapSDK for Web relies on a native inference engine (Emscripten-based) that consists of three files: `inference_engine.js`, `inference_engine.wasm`, and `inference_engine_worker.js`. These are packaged inside the `leap-sdk-wasm-js` KLIB [Web/LeapVoiceAssistantDemo/build.gradle.kts:36-39]().

### Automated Extraction: extractWasmVendor
A custom Gradle task, `extractWasmVendor`, is responsible for pulling these binaries out of the SDK archive so they can be served by the web server.

**Inference Engine Extraction Flow**
```mermaid
graph TD
    subgraph "Maven Central"
        KLIB["leap-sdk-wasm-js.klib"]
    end

    subgraph "Gradle Build"
        Task["extractWasmVendor (Copy Task)"]
        WasmStatic["build/wasmStatic/wasm/"]
    end

    subgraph "Webpack Pipeline"
        CWP["CopyWebpackPlugin"]
        Dist["build/dist/wasmJs/"]
    end

    KLIB -->|zipTree| Task
    Task -->|Extracts .wasm / .js| WasmStatic
    WasmStatic --> CWP
    CWP -->|Final Bundle| Dist
```
Sources: [Web/LeapVoiceAssistantDemo/build.gradle.kts:40-55](), [Web/LeapVoiceAssistantDemo/README.md:16-20]()

### Task Wiring
The `extractWasmVendor` task is wired into the standard Kotlin/Wasm lifecycle. It is a dependency for all tasks that trigger Webpack, including `wasmJsBrowserDevelopmentRun` (dev server) and `wasmJsBrowserDistribution` (production build) [Web/LeapVoiceAssistantDemo/build.gradle.kts:59-66]().

## Webpack Configuration (`webpack.config.d`)

The build system uses the `webpack.config.d` directory to inject custom logic into the Kotlin-generated Webpack configuration.

| Script | Purpose |
| :--- | :--- |
| `inference-engine-copy.js` | Uses `copy-webpack-plugin` to move the extracted binaries from `build/wasmStatic` to the final distribution folder [Web/LeapVoiceAssistantDemo/build.gradle.kts:37-39](). |
| `headers.js` | Sets **COOP** (*Cross-Origin-Opener-Policy*) and **COEP** (*Cross-Origin-Embedder-Policy*) headers to `same-origin` and `require-corp` respectively. This is mandatory for `SharedArrayBuffer` usage in the inference worker [Web/LeapVoiceAssistantDemo/README.md:28-30](). |
| `dev-proxy.js` | Proxies `/api/*` requests to `https://leap.liquid.ai` to allow the browser to fetch model manifests without encountering CORS issues during development [Web/LeapVoiceAssistantDemo/README.md:32-33](). |

## Runtime Entry Point

The HTML shell and Kotlin entry point work together to ensure the inference engine is initialized before the UI starts.

**System Initialization Logic**
```mermaid
sequenceDiagram
    participant B as Browser (index.html)
    participant IE as inference_engine.js
    participant K as Kotlin Wasm Bundle
    participant SDK as LeapSDK

    B->>IE: Load Script Tag
    Note over IE: Defines global LiquidInferenceEngine
    B->>K: Load leap-voice-assistant-demo-web.js
    K->>SDK: getLiquidInferenceEngineFactory()
    SDK->>IE: Access Global Engine
    K->>K: Main() Entry Point
```
Sources: [Web/LeapVoiceAssistantDemo/src/wasmJsMain/resources/index.html:20-23](), [Web/LeapVoiceAssistantDemo/README.md:58-62]()

## Build Tasks and Outputs

The project defines two primary workflows:

1.  **Development**: `wasmJsBrowserDevelopmentRun` [Web/LeapVoiceAssistantDemo/README.md:25-25]()
    *   Starts a development server at `http://localhost:8080`.
    *   Supports Hot Module Replacement (HMR) for UI changes.
    *   Applies the development proxy for manifest resolution.

2.  **Production**: `wasmJsBrowserDistribution` [Web/LeapVoiceAssistantDemo/README.md:38-38]()
    *   Compiles optimized Wasm.
    *   Generates a self-contained directory in `build/dist/wasmJs/productionExecutable/` [Web/LeapVoiceAssistantDemo/README.md:41-41]().
    *   The output includes the `index.html`, the Kotlin JS bundle, and the extracted `inference_engine` files [Web/LeapVoiceAssistantDemo/README.md:41-43]().

Sources: [Web/LeapVoiceAssistantDemo/build.gradle.kts:10-17](), [Web/LeapVoiceAssistantDemo/README.md:22-43]()

---

# Page: Web Runtime: Browser Audio and Inference Engine

# Web Runtime: Browser Audio and Inference Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/LeapVoiceAssistantDemo/app/proguard-rules.pro](Android/LeapVoiceAssistantDemo/app/proguard-rules.pro)
- [Web/LeapVoiceAssistantDemo/.gitignore](Web/LeapVoiceAssistantDemo/.gitignore)
- [Web/LeapVoiceAssistantDemo/README.md](Web/LeapVoiceAssistantDemo/README.md)
- [Web/LeapVoiceAssistantDemo/build.gradle.kts](Web/LeapVoiceAssistantDemo/build.gradle.kts)
- [Web/LeapVoiceAssistantDemo/gradle.properties](Web/LeapVoiceAssistantDemo/gradle.properties)
- [Web/LeapVoiceAssistantDemo/gradle/libs.versions.toml](Web/LeapVoiceAssistantDemo/gradle/libs.versions.toml)
- [Web/LeapVoiceAssistantDemo/gradle/wrapper/gradle-wrapper.jar](Web/LeapVoiceAssistantDemo/gradle/wrapper/gradle-wrapper.jar)
- [Web/LeapVoiceAssistantDemo/gradle/wrapper/gradle-wrapper.properties](Web/LeapVoiceAssistantDemo/gradle/wrapper/gradle-wrapper.properties)
- [Web/LeapVoiceAssistantDemo/gradlew](Web/LeapVoiceAssistantDemo/gradlew)
- [Web/LeapVoiceAssistantDemo/gradlew.bat](Web/LeapVoiceAssistantDemo/gradlew.bat)
- [Web/LeapVoiceAssistantDemo/settings.gradle.kts](Web/LeapVoiceAssistantDemo/settings.gradle.kts)
- [Web/LeapVoiceAssistantDemo/src/wasmJsMain/resources/index.html](Web/LeapVoiceAssistantDemo/src/wasmJsMain/resources/index.html)

</details>



This page documents the runtime environment and execution pipeline for the LeapSDK Web platform, specifically focusing on the `LeapVoiceAssistantDemo`. It covers the security requirements for multi-threaded WebAssembly, the mechanism for integrating the native inference engine into the browser, and the proxy configuration for model resolution.

## Browser Security and SharedArrayBuffer

The LeapSDK inference engine utilizes multi-threaded WebAssembly to achieve high-performance local inference. This requires the use of `SharedArrayBuffer`, which is restricted by modern browsers unless the page is in a "cross-origin isolated" state.

### COOP/COEP Headers
To enable `SharedArrayBuffer`, the server must provide specific HTTP response headers. In the development environment, these are injected via a Webpack configuration script:

| Header | Value | Purpose |
| :--- | :--- | :--- |
| `Cross-Origin-Opener-Policy` (COOP) | `same-origin` | Isolates the browsing context exclusively to same-origin documents. |
| `Cross-Origin-Embedder-Policy` (COEP) | `require-corp` | Prevents the document from loading cross-origin resources that don't explicitly allow it. |

**Sources:**
- [Web/LeapVoiceAssistantDemo/README.md:28-30]()
- [Web/LeapVoiceAssistantDemo/README.md:56-56]()

### Microphone Access (getUserMedia)
For the `AudioPipeline` to capture voice input, the browser requires a Secure Context. This means the application must be served over:
1. `HTTPS` (Production)
2. `http://localhost` (Development)

**Sources:**
- [Web/LeapVoiceAssistantDemo/README.md:13-14]()

---

## Inference Engine Integration

The inference engine consists of three primary vendor files: `inference_engine.js`, `inference_engine.wasm`, and `inference_engine_worker.js`. These are not manually downloaded but are bundled within the SDK's Kotlin library (`klib`).

### Extraction and Bundling Pipeline
The Gradle build system automates the extraction of these binaries so they can be served as static assets.

1.  **Extraction**: The `extractWasmVendor` task identifies the `leap-sdk-wasm-js` klib in the classpath and extracts the `wasm/` directory to `build/wasmStatic`. [Web/LeapVoiceAssistantDemo/build.gradle.kts:40-55]()
2.  **Dependency Wiring**: This task is linked to all Webpack tasks (development and distribution), ensuring binaries are present before the bundle is created. [Web/LeapVoiceAssistantDemo/build.gradle.kts:59-66]()
3.  **Webpack Copy**: The `copy-webpack-plugin` (referenced in `inference-engine-copy.js`) moves these files into the final distribution folder. [Web/LeapVoiceAssistantDemo/README.md:55-55]()

### Loading Sequence
The `index.html` file ensures that the Emscripten-based inference engine is initialized before the Kotlin/Wasm logic execution.

```mermaid
sequenceDiagram
    participant B as Browser
    participant IE as inference_engine.js
    participant K as leap-voice-assistant-demo-web.js
    
    B->>IE: Load Script
    Note over IE: Defines global LiquidInferenceEngine
    B->>K: Load Kotlin Bundle
    K->>IE: Call getLiquidInferenceEngineFactory()
    K->>B: Initialize Compose-for-Web UI
```

**Sources:**
- [Web/LeapVoiceAssistantDemo/src/wasmJsMain/resources/index.html:20-23]()
- [Web/LeapVoiceAssistantDemo/build.gradle.kts:36-39]()

---

## Data Flow: Audio and Inference

The web runtime bridges high-level Compose UI components with low-level browser APIs for audio I/O and Wasm execution.

### System Architecture: Code Entity Mapping

```mermaid
graph TD
    subgraph "Browser Environment"
        UA["navigator.mediaDevices.getUserMedia"]
        AC["AudioContext"]
        SAB["SharedArrayBuffer"]
    end

    subgraph "Web Runtime (Kotlin/Wasm)"
        AP["AudioPipeline.kt"]
        M["Main.kt"]
        VW["VoiceAssistantWidget"]
    end

    subgraph "Inference Engine (Worker Thread)"
        IEW["inference_engine_worker.js"]
        IEWasm["inference_engine.wasm"]
    end

    UA --> AP
    AP --> VW
    VW --> M
    M --> SAB
    SAB --> IEW
    IEW --> IEWasm
    IEWasm -- "Streaming Audio" --> AC
```

**Sources:**
- [Web/LeapVoiceAssistantDemo/README.md:59-62]()
- [Web/LeapVoiceAssistantDemo/README.md:4-6]()

---

## Model Resolution and Proxying

The Web SDK requires access to model manifests (e.g., for `LFM2.5-Audio-1.5B`). To avoid CORS issues during development and to simplify manifest resolution, the runtime uses a proxy.

### /api/* Proxy
In the development server, requests to `/api/*` are transparently proxied to `https://leap.liquid.ai`. This allows the SDK to resolve model configurations without requiring an API key or local manifest files.

**Sources:**
- [Web/LeapVoiceAssistantDemo/README.md:32-33]()
- [Web/LeapVoiceAssistantDemo/README.md:57-57]()

---

## Deployment Considerations

### Static Distribution
Running `./gradlew wasmJsBrowserDistribution` produces a self-contained bundle in `build/dist/wasmJs/productionExecutable/`. 

**Required Assets for Deployment:**
- `index.html`: The entry point.
- `leap-voice-assistant-demo-web.js`: Compiled Kotlin/Wasm logic.
- `inference_engine.js` / `wasm` / `_worker.js`: The native inference stack.

**Server Requirements:**
Any static web server (Nginx, Apache, etc.) can host the demo, provided it is configured to send the **COOP/COEP headers** described in the first section. Without these headers, the `inference_engine_worker.js` will fail to initialize the multi-threaded environment.

**Sources:**
- [Web/LeapVoiceAssistantDemo/README.md:38-43]()
- [Web/LeapVoiceAssistantDemo/build.gradle.kts:12-17]()

---

# Page: Audio Subsystem Deep Dive

# Audio Subsystem Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoScreen.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoScreen.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/MainActivity.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/MainActivity.kt)
- [iOS/LeapAudioDemo/LeapAudioDemo/Assets.xcassets/AccentColor.colorset/Contents.json](iOS/LeapAudioDemo/LeapAudioDemo/Assets.xcassets/AccentColor.colorset/Contents.json)
- [iOS/LeapAudioDemo/LeapAudioDemo/Assets.xcassets/AppIcon.appiconset/Contents.json](iOS/LeapAudioDemo/LeapAudioDemo/Assets.xcassets/AppIcon.appiconset/Contents.json)
- [iOS/LeapAudioDemo/LeapAudioDemo/Assets.xcassets/Contents.json](iOS/LeapAudioDemo/LeapAudioDemo/Assets.xcassets/Contents.json)
- [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoApp.swift](iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoApp.swift)
- [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift](iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift)
- [iOS/LeapAudioDemo/LeapAudioDemo/AudioPlaybackManager.swift](iOS/LeapAudioDemo/LeapAudioDemo/AudioPlaybackManager.swift)
- [iOS/LeapAudioDemo/LeapAudioDemo/AudioRecorder.swift](iOS/LeapAudioDemo/LeapAudioDemo/AudioRecorder.swift)
- [iOS/LeapAudioDemo/LeapAudioDemo/Resources/.gitkeep](iOS/LeapAudioDemo/LeapAudioDemo/Resources/.gitkeep)
- [iOS/LeapAudioDemo/LeapAudioDemo/Views/AudioDemoView.swift](iOS/LeapAudioDemo/LeapAudioDemo/Views/AudioDemoView.swift)
- [iOS/LeapAudioDemo/Makefile](iOS/LeapAudioDemo/Makefile)
- [iOS/LeapSloganExample/LeapSloganExample/SloganGeneratable.swift](iOS/LeapSloganExample/LeapSloganExample/SloganGeneratable.swift)
- [iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift](iOS/LeapSloganExample/LeapSloganExample/SloganStore.swift)
- [iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift](iOS/RecipeGenerator/RecipeGenerator/GeneratorViewModel.swift)

</details>



The audio subsystem provides a unified pipeline for real-time voice interaction with Liquid Foundation Models (LFMs). This system handles the transition from physical sound waves to digital PCM samples, through the LeapSDK inference engine, and back to audible sound via system speakers.

Both Android and iOS implementations follow a symmetrical architecture to ensure consistent behavior for features like 16 kHz recording, 24 kHz streaming playback, and automatic audio focus management.

### High-Level Audio Pipeline

The following diagram illustrates the lifecycle of an audio interaction, bridging the user's voice to the underlying code entities.

**Audio Lifecycle: User to Model to Speaker**

```mermaid
graph TD
    subgraph "Capture Phase (Natural Language Space)"
        "User Voice" --> Mic["Microphone"]
    end

    subgraph "Recording Subsystem (Code Entity Space)"
        Mic --> AR["AudioRecorder"]
        AR --> PS["PCM Float Samples (16kHz)"]
        PS --> CMC["ChatMessageContent.fromFloatSamples"]
    end

    subgraph "Inference Subsystem (LeapSDK)"
        CMC --> CV["Conversation.generateResponse"]
        CV --> MR["MessageResponse.audioSample"]
    end

    subgraph "Playback Subsystem (Code Entity Space)"
        MR --> AP["AudioPlayer / AudioPlaybackManager"]
        AP --> AT["AudioTrack / AVQueuePlayer"]
        AT --> SPK["Speaker"]
    end

    subgraph "Feedback (Natural Language Space)"
        SPK --> "AI Voice"
    end
```
Sources: [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt:17-21](), [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:137-139](), [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:135-136](), [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:198-200]()

---

## Audio Recording

The recording layer is responsible for capturing high-fidelity audio while maintaining low latency and memory safety. Both platforms standardize on **16 kHz Mono PCM Float** format, which is the native input requirement for the `LFM2.5-Audio-1.5B` model [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:39-39]().

### Platform Implementation
- **Android**: Uses the `AudioRecord` class with `ENCODING_PCM_FLOAT`. It implements a 60-second safety cutoff (`MAX_RECORDING_SECONDS`) to prevent Out-Of-Memory (OOM) errors during long sessions [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt:31-34]().
- **iOS**: Leverages `AVFoundation` for capture. The `AudioRecorder` class manages the session lifecycle and returns a structured `AudioCapture` object containing the samples and sample rate [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:103-107]().

For details, see [Audio Recording](#7.1).

Sources: [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt:22-36](), [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:99-117]()

---

## Audio Playback and Streaming

The playback system is designed for "streaming-first" interactions. Instead of waiting for the entire response to be generated, the SDK emits chunks of audio samples that are immediately queued for playback.

### Key Components
- **Streaming Mode**: Uses a producer-consumer pattern. On Android, this is managed via a `Channel<FloatArray>` with a capacity of 200 (`AUDIO_QUEUE_CAPACITY`) to provide backpressure and prevent OOM if the model generates audio faster than the hardware can play it [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt:50-56]().
- **Audio Focus**: Both platforms implement strict focus management. On Android, the `AudioManager.OnAudioFocusChangeListener` stops playback if another app (like a phone call) requests the audio focus [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt:70-86]().
- **One-Shot Playback**: Used for re-playing history items. On Android, this is handled by `AudioPlayer` via `AudioTrack`, while iOS uses `AudioPlaybackManager` for data-based playback [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt:34-40](), [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:125-127]().

For details, see [Audio Playback and Streaming](#7.2).

**Streaming Playback Logic Flow**

```mermaid
sequenceDiagram
    participant SDK as LeapSDK (Conversation)
    participant VM as ViewModel / Store
    participant Q as Audio Queue (Channel/AVQueue)
    participant HW as Hardware (AudioTrack/AVAudioEngine)

    SDK->>VM: MessageResponse.audioSample(samples, 24kHz)
    VM->>Q: writeStream(samples) / enqueue(samples)
    Note over Q: Buffer Capacity Check
    Q->>HW: write(buffer)
    HW-->>VM: onStreamingCompleted()
```
Sources: [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt:119-126](), [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt:163-165](), [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:198-200]()

---

## Cross-Platform Technical Comparison

| Feature | Android Implementation | iOS Implementation |
| :--- | :--- | :--- |
| **Recording API** | `AudioRecord` [AudioRecorder.kt:23]() | `AVFoundation` [AudioDemoStore.swift:34]() |
| **Playback API** | `AudioTrack` [AudioPlayer.kt:8]() | `AVFoundation` / `AudioPlaybackManager` [AudioDemoStore.swift:33]() |
| **Audio Format** | PCM Float 16kHz [AudioRecorder.kt:31]() | PCM Float 16kHz [AudioDemoStore.swift:135]() |
| **Streaming Buffer** | `Channel<FloatArray>` (200) [AudioPlayer.kt:55]() | `AVQueuePlayer` / Enqueue [AudioDemoStore.swift:199]() |
| **Focus Handling** | `AudioFocusRequest` [AudioPlayer.kt:94]() | `AVAudioSession` [AudioDemoStore.swift:40]() |

Sources: [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt:31-33](), [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt:55-56](), [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:33-40]()

---

# Page: Audio Recording

# Audio Recording

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AndroidStringProvider.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AndroidStringProvider.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoScreen.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoScreen.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioEncoder.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioEncoder.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayback.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayback.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecording.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecording.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/MainActivity.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/MainActivity.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/StringProvider.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/StringProvider.kt)
- [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioEncoderTest.kt](Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioEncoderTest.kt)
- [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioPlayback.kt](Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioPlayback.kt)
- [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioRecording.kt](Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioRecording.kt)
- [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/TestStringProvider.kt](Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/TestStringProvider.kt)
- [iOS/LeapAudioDemo/LeapAudioDemo/Assets.xcassets/AccentColor.colorset/Contents.json](iOS/LeapAudioDemo/LeapAudioDemo/Assets.xcassets/AccentColor.colorset/Contents.json)
- [iOS/LeapAudioDemo/LeapAudioDemo/Assets.xcassets/AppIcon.appiconset/Contents.json](iOS/LeapAudioDemo/LeapAudioDemo/Assets.xcassets/AppIcon.appiconset/Contents.json)
- [iOS/LeapAudioDemo/LeapAudioDemo/Assets.xcassets/Contents.json](iOS/LeapAudioDemo/LeapAudioDemo/Assets.xcassets/Contents.json)
- [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoApp.swift](iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoApp.swift)
- [iOS/LeapAudioDemo/LeapAudioDemo/AudioPlaybackManager.swift](iOS/LeapAudioDemo/LeapAudioDemo/AudioPlaybackManager.swift)
- [iOS/LeapAudioDemo/LeapAudioDemo/AudioRecorder.swift](iOS/LeapAudioDemo/LeapAudioDemo/AudioRecorder.swift)
- [iOS/LeapAudioDemo/LeapAudioDemo/Resources/.gitkeep](iOS/LeapAudioDemo/LeapAudioDemo/Resources/.gitkeep)
- [iOS/LeapAudioDemo/LeapAudioDemo/Views/AudioDemoView.swift](iOS/LeapAudioDemo/LeapAudioDemo/Views/AudioDemoView.swift)
- [iOS/LeapAudioDemo/Makefile](iOS/LeapAudioDemo/Makefile)

</details>



The audio recording subsystem provides a high-performance, low-latency pipeline for capturing microphone input and preparing it for model inference. Both Android and iOS implementations focus on capturing raw PCM float data, typically at 16 kHz, while enforcing safety limits to prevent memory exhaustion.

## Android Implementation

On Android, recording is managed by the `AudioRecorder` class [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt:22](), which implements the `AudioRecording` interface [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecording.kt:9](). It utilizes the `android.media.AudioRecord` API for low-level capture.

### Key Characteristics
*   **Format**: `ENCODING_PCM_FLOAT` at 16 kHz mono [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt:31-33]().
*   **Safety Limits**: Recording is capped at `MAX_RECORDING_SECONDS = 60` (approximately 960,000 samples) to prevent `OutOfMemoryError` [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt:34-35]().
*   **Concurrency**: Uses a background Coroutine on `Dispatchers.IO` to read samples in a blocking loop without stalling the UI thread [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt:90-94]().
*   **Thread Safety**: A `Mutex` (`samplesMutex`) protects the `recordedSamples` list during concurrent read/write operations [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt:26, 97]().

### Data Flow and Lifecycle
1.  **Initialization**: `start()` checks for `RECORD_AUDIO` permissions and initializes the `AudioRecord` object [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt:57-76]().
2.  **Capture**: The `recordingJob` reads from the hardware buffer into a `FloatArray`. Samples are appended to the internal list until the limit is reached or the job is cancelled [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt:94-109]().
3.  **Completion**: `stop()` cancels the job, releases hardware resources, and returns an `AudioCapture` data class containing the `FloatArray` [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt:145-170]().

**Sources**: [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt:1-197](), [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecording.kt:1-45]()

### Android Recording Logic Entity Map
The following diagram maps the high-level recording logic to the specific Android classes and functions.

Title: Android Recording Subsystem Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        Capture["Microphone Capture"]
        Storage["Sample Storage"]
        Control["Recording Lifecycle"]
    end

    subgraph "Code Entity Space (Android)"
        AR["class AudioRecorder"]
        Interface["interface AudioRecording"]
        Start["start(): Boolean"]
        Stop["stop(): AudioCapture?"]
        Job["recordingJob: Job"]
        List["recordedSamples: MutableList<Float>"]
    end

    Capture --> AR
    Storage --> List
    Control --> Start
    Control --> Stop
    AR -- implements --> Interface
    Start -- launches --> Job
    Job -- writes to --> List
    Stop -- returns --> List
```
**Sources**: [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt:22-26](), [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecording.kt:9-28]()

---

## iOS Implementation

The iOS `AudioRecorder` utilizes `AVFoundation` and `AVAudioEngine` to capture high-fidelity audio.

### Implementation Details
*   **Engine**: Uses `AVAudioEngine` with an `inputNode` tap on bus 0 [iOS/LeapAudioDemo/LeapAudioDemo/AudioRecorder.swift:5, 24-29]().
*   **Session Management**: Configures `AVAudioSession` with `.playAndRecord` category and `.defaultToSpeaker` options to ensure audio is routed correctly during multimodal interactions [iOS/LeapAudioDemo/LeapAudioDemo/AudioRecorder.swift:14-20]().
*   **Capture Mechanism**: An asynchronous `DispatchQueue` ("ai.leap.audio.recorder") handles appending samples from the `AVAudioPCMBuffer` to the internal `samples` array [iOS/LeapAudioDemo/LeapAudioDemo/AudioRecorder.swift:6, 38-40]().
*   **Output**: The `capture()` function returns a tuple `(samples: [Float], sampleRate: Int)?` and clears the internal buffer [iOS/LeapAudioDemo/LeapAudioDemo/AudioRecorder.swift:55-63]().

**Sources**: [iOS/LeapAudioDemo/LeapAudioDemo/AudioRecorder.swift:1-71]()

---

## WAV Encoding via AudioEncoder

To facilitate interoperability and network transmission, the system provides a utility to convert raw float samples into the standard WAV format.

### AudioEncoder.floatArrayToWav
This utility performs the following steps:
1.  **Header Generation**: Constructs a 44-byte RIFF header, including `WAVE` and `fmt ` chunks [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioEncoder.kt:29-42]().
2.  **Quantization**: Converts 32-bit float samples (range `[-1.0, 1.0]`) to 16-bit signed PCM integers [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioEncoder.kt:44-49]().
3.  **Clamping**: Ensures values outside the valid float range are clamped to `Short.MIN_VALUE` (-32768) or `Short.MAX_VALUE` (32767) [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioEncoder.kt:47]().
4.  **Endianness**: Writes all multi-byte values in **Little-Endian** format as required by the WAV specification [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioEncoder.kt:45, 61-78]().

**Sources**: [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioEncoder.kt:12-79]()

---

## Testing and Test Doubles

The recording subsystem is designed for testability using the "No-Mock" philosophy.

### FakeAudioRecording
A test double used in unit tests (e.g., `AudioDemoViewModelTest`) to simulate microphone input without hardware dependencies [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioRecording.kt:9]().
*   **Control**: Allows testers to set `startShouldSucceed` or provide a specific `captureToReturn` [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioRecording.kt:23-26]().
*   **Verification**: Tracks `startCallCount`, `stopCallCount`, and `cancelCallCount` to verify ViewModel logic [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioRecording.kt:13-20]().

### AudioEncoderTest
Verifies the bit-perfect construction of WAV files, ensuring correct headers and PCM sample conversion.

**Sources**: [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioRecording.kt:1-55](), [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioEncoderTest.kt:1-206]()

### Audio Recording Pipeline
This diagram illustrates the flow from physical hardware to the final data structure.

Title: Cross-Platform Audio Capture Pipeline
```mermaid
graph LR
    subgraph "Hardware/OS"
        Mic["Microphone"]
        Buffer["Hardware Buffer"]
    end

    subgraph "Platform Implementation"
        Recorder["AudioRecorder Class"]
        Loop["Capture Loop / Tap"]
    end

    subgraph "Data Structures"
        Raw["FloatArray / [Float]"]
        Capture["AudioCapture / Capture Tuple"]
    end

    Mic --> Buffer
    Buffer --> Loop
    Loop -- "Mutex/DispatchQueue" --> Raw
    Raw --> Capture
    Capture -- "AudioEncoder" --> WAV["WAV ByteArray"]
```
**Sources**: [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt:94-103](), [iOS/LeapAudioDemo/LeapAudioDemo/AudioRecorder.swift:29-40](), [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioEncoder.kt:23-53]()

---

# Page: Audio Playback and Streaming

# Audio Playback and Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AndroidStringProvider.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AndroidStringProvider.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoScreen.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoScreen.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioEncoder.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioEncoder.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayback.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayback.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecording.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecording.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/MainActivity.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/MainActivity.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/StringProvider.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/StringProvider.kt)
- [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioEncoderTest.kt](Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioEncoderTest.kt)
- [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioPlayback.kt](Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioPlayback.kt)
- [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioRecording.kt](Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioRecording.kt)
- [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/TestStringProvider.kt](Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/TestStringProvider.kt)
- [iOS/LeapAudioDemo/LeapAudioDemo/Assets.xcassets/AccentColor.colorset/Contents.json](iOS/LeapAudioDemo/LeapAudioDemo/Assets.xcassets/AccentColor.colorset/Contents.json)
- [iOS/LeapAudioDemo/LeapAudioDemo/Assets.xcassets/AppIcon.appiconset/Contents.json](iOS/LeapAudioDemo/LeapAudioDemo/Assets.xcassets/AppIcon.appiconset/Contents.json)
- [iOS/LeapAudioDemo/LeapAudioDemo/Assets.xcassets/Contents.json](iOS/LeapAudioDemo/LeapAudioDemo/Assets.xcassets/Contents.json)
- [iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoApp.swift](iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoApp.swift)
- [iOS/LeapAudioDemo/LeapAudioDemo/AudioPlaybackManager.swift](iOS/LeapAudioDemo/LeapAudioDemo/AudioPlaybackManager.swift)
- [iOS/LeapAudioDemo/LeapAudioDemo/AudioRecorder.swift](iOS/LeapAudioDemo/LeapAudioDemo/AudioRecorder.swift)
- [iOS/LeapAudioDemo/LeapAudioDemo/Resources/.gitkeep](iOS/LeapAudioDemo/LeapAudioDemo/Resources/.gitkeep)
- [iOS/LeapAudioDemo/LeapAudioDemo/Views/AudioDemoView.swift](iOS/LeapAudioDemo/LeapAudioDemo/Views/AudioDemoView.swift)
- [iOS/LeapAudioDemo/Makefile](iOS/LeapAudioDemo/Makefile)

</details>



The audio playback subsystem in the LeapSDK examples is designed to handle both low-latency streaming of AI-generated audio and one-shot playback of complete audio messages. It manages platform-specific audio hardware, handles system-level audio focus, and implements backpressure mechanisms to ensure smooth playback when the model generates audio faster than it can be played.

## Android Implementation: AudioPlayer

The Android implementation uses the `AudioTrack` API to provide fine-grained control over audio buffers. It supports two primary modes: `MODE_STATIC` for playing pre-recorded or fully generated clips, and `MODE_STREAM` for real-time streaming of audio chunks as they arrive from the model [[Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt:34-40]]().

### Key Components and Data Flow

1.  **Audio Queue Management**: A `Channel<FloatArray>` with a capacity of `AUDIO_QUEUE_CAPACITY = 200` acts as a buffer [[Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt:48-56]](). This capacity provides approximately 8-10 seconds of buffering at 24kHz to handle generation bursts [[Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt:53-54]]().
2.  **Backpressure**: The `writeStream` function uses `trySend` to attempt to queue samples. If the channel is full, it returns `false`, allowing the caller to handle backpressure [[Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayback.kt:21-30]]().
3.  **Audio Focus**: The player requests `AUDIOFOCUS_GAIN` with `CONTENT_TYPE_SPEECH` [[Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt:95-103]](). It listens for focus loss (e.g., phone calls) via `focusChangeListener` and stops playback immediately to respect system priority [[Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt:70-86]]().
4.  **Graceful Shutdown**: 
    *   `finishStreaming()`: Closes the channel but allows the `AudioTrack` to drain the remaining buffered samples. This is used when the model finishes generating [[Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayback.kt:32-39]]().
    *   `stopStreaming()`: Immediately cancels the `streamingJob` and releases resources [[Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayback.kt:41-47]]().

### Android Audio Data Flow

The following diagram maps the logical audio flow to specific code entities in the Android `AudioPlayer`.

**Diagram: Android Audio Playback Pipeline**
```mermaid
graph TD
    subgraph "Model Space"
        "MessageResponse.AudioSample"["MessageResponse.AudioSample"]
    end

    subgraph "AudioPlayer Entity Space"
        "writeStream"["AudioPlayer.writeStream(samples)"]
        "audioQueue"["audioQueue: Channel<FloatArray>(200)"]
        "streamingJob"["streamingJob: CoroutineScope.launch"]
        "audioTrack"["audioTrack: AudioTrack (MODE_STREAM)"]
    end

    subgraph "Android System Space"
        "AudioManager"["AudioManager (AUDIOFOCUS_GAIN)"]
        "Hardware"["Device Speakers"]
    end

    "MessageResponse.AudioSample" -- "Invokes" --> "writeStream"
    "writeStream" -- "trySend" --> "audioQueue"
    "audioQueue" -- "Receive" --> "streamingJob"
    "streamingJob" -- "write(PCM_FLOAT)" --> "audioTrack"
    "audioTrack" -- "Audio Focus" --> "AudioManager"
    "audioTrack" -- "Analog Output" --> "Hardware"
```
**Sources:** [[Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt:41-56]](), [[Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayback.kt:9-82]]()

---

## iOS Implementation: AudioPlaybackManager

On iOS, the `AudioPlaybackManager` leverages `AVFoundation` to manage audio sessions and playback. It is designed to handle the interleaved text and audio responses provided by the `LFM2.5-Audio` models [[iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:22-23]]().

### Streaming vs. Static Playback
*   **Streaming**: As the `Conversation.generateResponse` stream emits `.audioSample(samples, sampleRate)` events, the store calls `playbackManager.enqueue(samples: samples, sampleRate: sampleRate)` [[iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:198-199]]().
*   **Static**: Once a response is complete, if the final message contains a full audio track, it is played via `playbackManager.play(wavData: audioData)` [[iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:231-233]]().

### Implementation Details
*   **Session Management**: The `prepareSession()` method configures the `AVAudioSession` category to `.playAndRecord` with `.defaultToSpeaker` and `.allowBluetooth` options [[iOS/LeapAudioDemo/LeapAudioDemo/AudioRecorder.swift:14-19]]().
*   **Cleanup**: Before starting a new generation, `playbackManager.reset()` is called to clear any pending buffers and stop active playback [[iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:164]]().

### iOS Audio Data Flow

The following diagram illustrates how the `AudioDemoStore` coordinates between the SDK stream and the `AudioPlaybackManager`.

**Diagram: iOS Audio Streaming Logic**
```mermaid
graph TD
    subgraph "LeapSDK Stream"
        "generateResponse"["Conversation.generateResponse()"]
        "Event"["AsyncThrowingStream<MessageResponse>"]
    end

    subgraph "AudioDemoStore (MainActor)"
        "handleEvent"["AudioDemoStore.handle(_ event: MessageResponse)"]
        "caseAudio"["case .audioSample(samples, rate)"]
    end

    subgraph "AVFoundation Integration"
        "enqueue"["AudioPlaybackManager.enqueue(samples, rate)"]
        "AVAudioEngine"["AVAudioEngine / AVAudioPlayerNode"]
    end

    "generateResponse" --> "Event"
    "Event" -- "for try await" --> "handleEvent"
    "handleEvent" --> "caseAudio"
    "caseAudio" -- "Streaming Chunks" --> "enqueue"
    "enqueue" --> "AVAudioEngine"
```
**Sources:** [[iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:170-206]](), [[iOS/LeapAudioDemo/LeapAudioDemo/AudioRecorder.swift:4-10]]()

---

## Technical Comparison

| Feature | Android (`AudioPlayer`) | iOS (`AudioPlaybackManager`) |
| :--- | :--- | :--- |
| **Engine** | `android.media.AudioTrack` [[Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt:8]]() | `AVFoundation` [[iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:1]]() |
| **Format** | `ENCODING_PCM_FLOAT` [[Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt:169]]() | `PCM Float` (Native) |
| **Backpressure** | `Channel(200)` + `trySend` [[Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt:55]]() | Managed by `AVAudioEngine` queue |
| **Focus/Session** | `AudioManager.requestAudioFocus` [[Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt:93]]() | `AVAudioSession.setActive` [[iOS/LeapAudioDemo/LeapAudioDemo/AudioRecorder.swift:20]]() |
| **Cleanup** | `cleanupMutex` with `withTimeout` [[Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt:46]]() | `playbackManager.reset()` [[iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:164]]() |

## Lifecycle and Cleanup

Proper resource management is critical to avoid audio hardware lockup or memory leaks:

1.  **ViewModel/Store Clearing**: On Android, `AudioPlayer.release()` is called to abandon audio focus and release the `AudioTrack` [[Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayback.kt:76-81]]().
2.  **Concurrency Safety**: The Android implementation uses a `cleanupMutex` to ensure that resource releases are atomic and don't conflict with new playback requests [[Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt:46]]().
3.  **Initialization Validation**: `AudioTrack` initialization is checked against `AudioTrack.STATE_INITIALIZED` before playback begins to prevent native crashes [[Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecorder.kt:66-72]]().
4.  **Callbacks**: Both platforms implement completion callbacks (`onPlaybackCompleted`, `onStreamingCompleted`) to update UI state, such as resetting "play" buttons or clearing "is playing" flags [[Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:74-87]]().

**Sources:** [[Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayer.kt:34-195]](), [[Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayback.kt:1-82]](), [[iOS/LeapAudioDemo/LeapAudioDemo/AudioDemoStore.swift:158-206]](), [[Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModel.kt:66-87]]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/android-leap-chat-test.yml](.github/workflows/android-leap-chat-test.yml)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AndroidStringProvider.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AndroidStringProvider.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioEncoder.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioEncoder.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayback.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayback.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecording.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecording.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/StringProvider.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/StringProvider.kt)
- [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioEncoderTest.kt](Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioEncoderTest.kt)
- [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioPlayback.kt](Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioPlayback.kt)
- [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioRecording.kt](Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioRecording.kt)
- [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/TestStringProvider.kt](Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/TestStringProvider.kt)
- [Android/LeapChat/app/src/androidTest/java/ai/liquid/leapchat/MainActivityTest.kt](Android/LeapChat/app/src/androidTest/java/ai/liquid/leapchat/MainActivityTest.kt)
- [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/views/AssistantMessage.kt](Android/LeapChat/app/src/main/java/ai/liquid/leapchat/views/AssistantMessage.kt)
- [Android/LeapChat/app/src/main/res/values/strings.xml](Android/LeapChat/app/src/main/res/values/strings.xml)

</details>



This page provides a high-level overview of the testing strategy employed across the LeapSDK Examples repository. The project emphasizes a "no-mock" philosophy, favoring **Fakes** and **Test Doubles** to ensure tests remain maintainable and reflect real-world behavior. The testing suite covers business logic, state transitions in MVI/MVVM architectures, and utility functions for audio processing.

## Testing Philosophy

The repository follows a strict testing discipline to ensure the stability of AI-driven mobile applications:

*   **No-Mock Philosophy**: Instead of using mocking frameworks (like Mockito), the project uses hand-written **Fakes**. This avoids brittle tests that are over-coupled to internal implementation details [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioPlayback.kt:9-9]().
*   **Arrange-Act-Assert (AAA)**: Tests are structured to clearly define the initial state, the action being performed, and the expected outcome [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioPlayback.kt:11-25]().
*   **Framework Independence**: Core business logic is abstracted from platform APIs. For example, the `StringProvider` interface allows testing ViewModels without an Android `Context` [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/StringProvider.kt:10-19]().
*   **Robolectric for Android**: For tests that require Android framework classes (like `AndroidViewModel`), Robolectric is used to run tests on the JVM without needing a physical device.

### Test Entity Mapping

The following diagram illustrates how testing entities relate to the production code they exercise.

**Test-to-Production Relationship**
```mermaid
graph TD
    subgraph "Test Space"
        T1["AudioDemoViewModelRobolectricTest"]
        T2["AudioEncoderTest"]
        T3["FakeAudioRecording"]
        T4["TestStringProvider"]
        T5["FakeAudioPlayback"]
    end

    subgraph "Code Entity Space"
        C1["AudioDemoViewModel"]
        C2["AudioEncoder"]
        C3["AudioRecording"]
        C4["StringProvider"]
        C5["AudioPlayback"]
    end

    T1 -- "exercises" --> C1
    T2 -- "exercises" --> C2
    T3 -- "implements" --> C3
    T4 -- "implements" --> C4
    T5 -- "implements" --> C5
    C1 -- "depends on" --> C3
    C1 -- "depends on" --> C4
    C1 -- "depends on" --> C5
```
Sources: [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecording.kt:9-10](), [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioRecording.kt:9-10](), [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioPlayback.kt:27-32](), [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/TestStringProvider.kt:16-16]().

## Android Testing Strategy

Android testing is split between local unit tests and instrumented tests. The `LeapAudioDemo` and `YouTubeSummarizer` serve as primary references for testing complex state machines and asynchronous data pipelines.

*   **ViewModel Testing**: Verifies MVI/MVVM state transitions and side effects using Fakes like `FakeAudioPlayback` [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioPlayback.kt:13-25]().
*   **Audio Utilities**: `AudioEncoderTest` validates the low-level conversion of `FloatArray` samples to 16-bit PCM WAV headers, including RIFF chunk verification and clamping logic [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioEncoderTest.kt:15-20](), [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioEncoderTest.kt:124-146]().
*   **Test Doubles**: `FakeAudioRecording` and `FakeAudioPlayback` allow simulating microphone input and speaker output without hardware access [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioRecording.kt:4-9](), [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioPlayback.kt:4-9]().
*   **Resource Mocking**: `TestStringProvider` allows unit tests to set specific string values for resource IDs without an Android `Context` [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/TestStringProvider.kt:16-27]().

For details, see [Android Testing](#8.1).

## iOS Testing Strategy

The iOS examples leverage XCTest for both unit and UI testing. The projects are configured using XcodeGen, which defines test targets in the `project.yml` file.

*   **Unit Tests**: Focused on the `@Observable` stores (e.g., `ChatStore`) to ensure the message pipeline correctly handles responses from the SDK.
*   **UI Tests**: Basic launch tests and view hierarchy verification using `LeapChatExampleUITests`.
*   **Environment**: Guidance is provided for running tests on simulators versus real devices, particularly for features requiring the Neural Engine.

For details, see [iOS Testing](#8.2).

## Continuous Integration

The repository includes GitHub Actions workflows that automatically run tests on every pull request to the `main` branch [ .github/workflows/android-leap-chat-test.yml:1-14]().

| Workflow | Platform | Command / Task | Description |
| :--- | :--- | :--- | :--- |
| `android-leap-chat-test.yml` | Android | `./gradlew :app:assembleAndroidTest` [ .github/workflows/android-leap-chat-test.yml:41-41]() | Builds E2E tests for LeapChat. |
| `android-leap-chat-test.yml` | Android | `gcloud firebase test android run` [ .github/workflows/android-leap-chat-test.yml:53-57]() | Runs instrumentation tests on Firebase Test Lab using a `MediumPhone.arm` device. |
| `android-leap-chat-test.yml` | Android | `./gradlew :app:test` [ .github/workflows/android-leap-chat-test.yml:73-73]() | Runs unit tests for the YouTubeSummarizer app. |

### Testing Architecture

**Audio Recording Test Flow**
```mermaid
sequenceDiagram
    participant T as AudioDemoViewModelTest
    participant VM as AudioDemoViewModel
    participant F as FakeAudioRecording
    
    T->>VM: onEvent(StartRecording)
    VM->>F: start()
    F-->>VM: true
    Note over VM: State updated to Recording
    T->>VM: onEvent(StopRecording)
    VM->>F: stop()
    F-->>VM: AudioCapture(samples, 16000)
    Note over VM: State updated to Idle, message added
```
Sources: [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecording.kt:18-28](), [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioRecording.kt:28-40]().

## Child Pages

*   [Android Testing](#8.1) — Detailed breakdown of Android unit tests, Robolectric setup, and audio fakes.
*   [iOS Testing](#8.2) — Detailed breakdown of iOS XCTest bundles and UI testing configurations.

---

# Page: Android Testing

# Android Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/android-leap-chat-test.yml](.github/workflows/android-leap-chat-test.yml)
- [Android/LeapAudioDemo/app/src/main/AndroidManifest.xml](Android/LeapAudioDemo/app/src/main/AndroidManifest.xml)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AndroidStringProvider.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AndroidStringProvider.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioEncoder.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioEncoder.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayback.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioPlayback.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecording.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecording.kt)
- [Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/StringProvider.kt](Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/StringProvider.kt)
- [Android/LeapAudioDemo/app/src/main/res/values/strings.xml](Android/LeapAudioDemo/app/src/main/res/values/strings.xml)
- [Android/LeapAudioDemo/app/src/main/res/xml/network_security_config.xml](Android/LeapAudioDemo/app/src/main/res/xml/network_security_config.xml)
- [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModelRobolectricTest.kt](Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModelRobolectricTest.kt)
- [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModelTest.kt](Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModelTest.kt)
- [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioEncoderTest.kt](Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioEncoderTest.kt)
- [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioRecorderTest.kt](Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioRecorderTest.kt)
- [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioPlayback.kt](Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioPlayback.kt)
- [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioRecording.kt](Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioRecording.kt)
- [Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/TestStringProvider.kt](Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/TestStringProvider.kt)
- [Android/LeapChat/app/src/androidTest/java/ai/liquid/leapchat/MainActivityTest.kt](Android/LeapChat/app/src/androidTest/java/ai/liquid/leapchat/MainActivityTest.kt)
- [Android/LeapChat/app/src/main/java/ai/liquid/leapchat/views/AssistantMessage.kt](Android/LeapChat/app/src/main/java/ai/liquid/leapchat/views/AssistantMessage.kt)
- [Android/LeapChat/app/src/main/res/values/strings.xml](Android/LeapChat/app/src/main/res/values/strings.xml)
- [Android/YouTubeSummarizer/app/src/test/java/com/tldw/app/data/remote/YouTubeApiServiceTest.kt](Android/YouTubeSummarizer/app/src/test/java/com/tldw/app/data/remote/YouTubeApiServiceTest.kt)

</details>



This page documents the testing infrastructure for Android examples in the LeapSDK repository. The testing strategy prioritizes a "no-mock" philosophy, utilizing **Test Doubles** (Fakes) and **Robolectric** to verify ViewModel logic, audio utility correctness, and network integration without requiring physical hardware for unit tests.

## ViewModel Testing

The `AudioDemoViewModel` is tested using two distinct approaches: pure unit tests for state structure and Robolectric-based tests for behavior and lifecycle.

### AudioDemoViewModelTest (Unit)
Focuses on the data integrity of `AudioDemoState` and `AudioDemoMessage`. It verifies that state updates (messages, input text, status) behave as expected when copied.
*   **Key Checks**: Initial state defaults `[Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModelTest.kt:41-53]()`, message ID uniqueness `[Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModelTest.kt:150-157]()`, and correct identification of User vs Assistant roles `[Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModelTest.kt:136-147]()`.

### AudioDemoViewModelRobolectricTest (Behavior)
Uses `RobolectricTestRunner` to provide an Android environment (SDK 31) for `AndroidViewModel` instantiation `[Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModelRobolectricTest.kt:41-43]()`. It utilizes the `Turbine` library to test `StateFlow` emissions.
*   **Event Handling**: Verifies that `AudioDemoEvent.UpdateInputText` correctly flows into the state `[Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModelRobolectricTest.kt:109-118]()`.
*   **Recording Lifecycle**: Tests the transition from `RecordingState.Idle` to `RecordingState.Recording` upon `StartRecording` events `[Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModelRobolectricTest.kt:140-150]()`.
*   **Side Effects**: Ensures that `RecordingFailed` events trigger a `ShowSnackbar` side effect via `SharedFlow` `[Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModelRobolectricTest.kt:175-202]()`.

**Sources:** `[Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModelTest.kt]()`, `[Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioDemoViewModelRobolectricTest.kt]()`

---

## Audio Infrastructure Testing

Testing audio requires handling hardware abstractions through the `AudioRecording` and `AudioPlayback` interfaces.

### AudioRecorder and Data Models
`AudioRecorderTest` verifies the `AudioCapture` data class, ensuring it correctly holds samples and sample rates `[Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioRecorderTest.kt:19-27]()`.

### Audio Encoding (WAV)
`AudioEncoderTest` provides high-fidelity verification of the `AudioEncoder.floatArrayToWav` utility `[Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioEncoder.kt:23]()`.
*   **Header Verification**: Validates the 44-byte RIFF/WAVE header structure `[Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioEncoderTest.kt:18-31]()`.
*   **PCM Conversion**: Confirms that float samples in range `[-1.0, 1.0]` are correctly mapped to 16-bit signed integers `[Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioEncoderTest.kt:34-47]()`.
*   **Clamping**: Ensures values exceeding the float range are clamped to `Short.MIN_VALUE` or `Short.MAX_VALUE` `[Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioEncoderTest.kt:124-145]()`.

**Audio Recording Test Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User stops recording"]
        Result["State becomes Idle"]
    end

    subgraph "Code Entity Space"
        Event["AudioDemoEvent.StopRecording"]
        ViewModel["AudioDemoViewModel"]
        FakeRec["FakeAudioRecording"]
        Capture["AudioRecording.AudioCapture"]
        State["AudioDemoState.recordingState"]
    end

    UserAction --> Event
    Event -->|onEvent| ViewModel
    ViewModel -->|stop()| FakeRec
    FakeRec -.->|returns| Capture
    Capture -->|triggers| State
    State --> Result
```

**Sources:** `[Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioRecorderTest.kt]()`, `[Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/AudioEncoderTest.kt]()`, `[Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/AudioRecording.kt]()`

---

## YouTube Summarizer Testing

The `YouTubeSummarizer` app uses `MockWebServer` to test its network layer and `YouTubeApiService`.

### YouTubeApiServiceTest
Verifies InnerTube API integration by mocking JSON and XML responses.
*   **Data Parsing**: Ensures `fetchInnerTubeData` correctly parses video details (ID, title, author) from JSON `[Android/YouTubeSummarizer/app/src/test/java/com/tldw/app/data/remote/YouTubeApiServiceTest.kt:39-70]()`.
*   **Request Validation**: Checks that POST requests include the correct `videoId` in the body and the `Accept-Language` header `[Android/YouTubeSummarizer/app/src/test/java/com/tldw/app/data/remote/YouTubeApiServiceTest.kt:73-86]()`.
*   **Error Handling**: Confirms that HTTP 403 or 404 errors throw an `IOException` `[Android/YouTubeSummarizer/app/src/test/java/com/tldw/app/data/remote/YouTubeApiServiceTest.kt:88-92]()`.

**Sources:** `[Android/YouTubeSummarizer/app/src/test/java/com/tldw/app/data/remote/YouTubeApiServiceTest.kt]()`

---

## Test Doubles and Utilities

### FakeAudioPlayback and FakeAudioRecording
These fakes implement the audio interfaces to track calls without using `AudioTrack` or `AudioRecord`.
*   **FakeAudioPlayback**: Tracks `playCallCount`, `startStreamingCallCount`, and `streamingChunks` `[Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioPlayback.kt:42-75]()`. It provides `simulatePlaybackCompleted()` to trigger ViewModel callbacks `[Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioPlayback.kt:136-139]()`.
*   **FakeAudioRecording**: Tracks `start()` and `stop()` calls and returns a configurable `AudioCapture` `[Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioRecording.kt:9-40]()`.

### TestStringProvider
Implements `StringProvider` `[Android/LeapAudioDemo/app/src/main/kotlin/ai/liquid/leapaudiodemo/StringProvider.kt:10]()`. It maintains an internal map of resource IDs to strings, bypassing the Android `Context` during unit tests `[Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/TestStringProvider.kt:16-37]()`.

**Test Component Mapping**
```mermaid
classDiagram
    class StringProvider {
        <<interface>>
        +getString(resId, formatArgs)
    }
    class TestStringProvider {
        -strings: Map
        +setString(resId, value)
    }
    class AudioRecording {
        <<interface>>
        +start()
        +stop()
    }
    class FakeAudioRecording {
        +startCallCount: Int
        +captureToReturn: AudioCapture
    }
    class AudioPlayback {
        <<interface>>
        +play(samples, sampleRate)
        +startStreaming(sampleRate)
    }
    class FakeAudioPlayback {
        +playCallCount: Int
        +streamingChunks: List
    }

    StringProvider <|-- TestStringProvider
    AudioRecording <|-- FakeAudioRecording
    AudioPlayback <|-- FakeAudioPlayback
```

**Sources:** `[Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioPlayback.kt]()`, `[Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/FakeAudioRecording.kt]()`, `[Android/LeapAudioDemo/app/src/test/kotlin/ai/liquid/leapaudiodemo/TestStringProvider.kt]()`

---

## Continuous Integration (CI)

The Android test suite is executed via GitHub Actions in the `android-leap-chat-test.yml` workflow.

*   **LeapChat E2E**: Builds the app and runs instrumentation tests on **Firebase Test Lab** using a `MediumPhone.arm` device `[ .github/workflows/android-leap-chat-test.yml:38-57]()`.
*   **YouTubeSummarizer Unit Tests**: Executes `./gradlew :app:test` on an `ubuntu-24.04` runner using JDK 21 `[ .github/workflows/android-leap-chat-test.yml:59-73]()`.

**Sources:** `[.github/workflows/android-leap-chat-test.yml]()`

---

# Page: iOS Testing

# iOS Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/RecipeGenerator/README.md](Android/RecipeGenerator/README.md)
- [iOS/LeapAudioDemo/project.yml](iOS/LeapAudioDemo/project.yml)
- [iOS/LeapChatExample/LeapChatExample/ChatStore.swift](iOS/LeapChatExample/LeapChatExample/ChatStore.swift)
- [iOS/LeapChatExample/project.yml](iOS/LeapChatExample/project.yml)
- [iOS/LeapSloganExample/project.yml](iOS/LeapSloganExample/project.yml)
- [iOS/LeapVLMExample/project.yml](iOS/LeapVLMExample/project.yml)
- [iOS/README.md](iOS/README.md)
- [iOS/RecipeGenerator/project.yml](iOS/RecipeGenerator/project.yml)

</details>



This page documents the testing infrastructure for the iOS examples in the LeapSDK repository. The testing strategy focuses on maintaining high reliability for multimodal LLM interactions through a combination of unit tests for business logic and UI tests for application flow.

## Test Infrastructure Overview

The iOS testing environment is defined using **XcodeGen** via `project.yml` files, which automatically generate the necessary XCTest targets and build phases. Each major example, such as `LeapChatExample`, includes dedicated bundles for unit and UI testing.

### Target Configuration
Testing targets are defined as separate entities in the `project.yml` configuration. They are linked to the primary application target to allow testing of internal symbols.

| Target Name | Type | Purpose |
| :--- | :--- | :--- |
| `LeapChatExampleTests` | `bundle.unit-test` | Validates `ChatStore` logic and SDK integration. |
| `LeapChatExampleUITests` | `bundle.ui-testing` | Automates UI interactions and launch performance. |

The following diagram illustrates the relationship between the application targets and their testing counterparts:

**Target Dependency Mapping**
```mermaid
graph TD
    subgraph "Application_Space"
        A["LeapChatExample (App)"]
    end

    subgraph "Test_Space"
        B["LeapChatExampleTests (Unit)"]
        C["LeapChatExampleUITests (UI)"]
    end

    B -- "depends_on" --> A
    C -- "depends_on" --> A
```
Sources: [iOS/LeapChatExample/project.yml:70-95]()

## Unit Testing (`LeapChatExampleTests`)

The unit test bundle targets the core logic of the application, specifically the `@Observable` store classes that manage LeapSDK state.

### Implementation Details
The unit tests verify the state machine within the `ChatStore` class. Key behaviors under test include:
* **Model Lifecycle**: Ensuring `Leap.shared.load` [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:33-33]() correctly transitions `isModelLoading` [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:10-10]() and populates the `modelRunner` [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:15-15]().
* **Message Handling**: Validating that `ChatMessage_withArray` [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:105-105]() objects are correctly constructed from `attachedImage` [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:12-12]() and text inputs.
* **Streaming Response**: Monitoring the `currentAssistantMessage` [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:11-11]() as the `AsyncThrowingStream` [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:119-121]() emits chunks.

Sources: [iOS/LeapChatExample/project.yml:70-82](), [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:5-170]()

## UI Testing (`LeapChatExampleUITests`)

UI tests utilize the `XCTest` framework to interact with the SwiftUI hierarchy. These tests ensure that the multimodal chat interface remains functional across different iOS versions.

### Launch Tests
Automated launch tests verify the application can boot into a steady state without crashing. This is critical because the model loading process occurs early in the app lifecycle via `setupModel()` [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:18-18]().

### User Flow Validation
The UI tests simulate user behavior such as:
1. Typing text into the `ChatInputView`.
2. Tapping the send button to trigger `send()` [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:80-80]().
3. Observing the `isLoading` [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:9-9]() state and subsequent `MessageBubble` [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:8-8]() updates.

**UI Component Testing Map**
```mermaid
graph LR
    subgraph "Code_Entity_Space"
        UI["LeapChatExampleUITests"]
        V1["MessagesListView"]
        V2["ChatInputView"]
        S1["ChatStore"]
    end

    subgraph "Interaction_Space"
        UI -- "types_in" --> V2
        UI -- "triggers" --> S1
        UI -- "asserts_content" --> V1
    end
```
Sources: [iOS/LeapChatExample/project.yml:83-95](), [iOS/LeapChatExample/LeapChatExample/ChatStore.swift:79-154]()

## Execution Guidance

### Simulator vs. Device
While unit tests for basic Swift logic can run on the iOS Simulator, LeapSDK performs heavy inference that is optimized for physical hardware.

* **Simulator**: Useful for testing UI layout, `ChatStore` state transitions, and general navigation.
* **Physical Device**: Required for performance profiling and verifying actual model inference. Since the `deploymentTarget` is set to **iOS 17.0** [iOS/LeapChatExample/project.yml:7-7](), tests must be executed on compatible hardware to utilize the latest Neural Engine optimizations.

### Configuration in project.yml
The test targets inherit settings from the main application, ensuring consistent Swift versions and deployment targets.

```yaml
LeapChatExampleTests:
  type: bundle.unit-test
  platform: iOS
  sources:
    - path: LeapChatExampleTests
  dependencies:
    - target: LeapChatExample
  settings:
    base:
      PRODUCT_BUNDLE_IDENTIFIER: ai.liquid.examples.LeapChatExampleTests
      SWIFT_VERSION: "5.9"
      IPHONEOS_DEPLOYMENT_TARGET: "17.0"
```
Sources: [iOS/LeapChatExample/project.yml:70-82](), [iOS/LeapSloganExample/project.yml:47-50]()

---

# Page: Glossary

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