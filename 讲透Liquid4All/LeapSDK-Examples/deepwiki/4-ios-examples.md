<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/LeapSDK-Examples · page 4 iOS Examples · fetched 2026-11-26 -->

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

