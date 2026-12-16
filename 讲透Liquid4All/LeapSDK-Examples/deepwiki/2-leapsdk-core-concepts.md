<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/LeapSDK-Examples · page 2 LeapSDK Core Concepts · fetched 2026-11-26 -->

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

