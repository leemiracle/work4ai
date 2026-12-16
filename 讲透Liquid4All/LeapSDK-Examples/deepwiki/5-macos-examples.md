<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/LeapSDK-Examples · page 5 macOS Examples · fetched 2026-11-26 -->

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

