<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · extra page iOS Slogan Generator · fetched 2026-11-26 -->

# iOS Slogan Generator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/car-maker-identification/README.md](examples/car-maker-identification/README.md)
- [examples/invoice-parser/README.md](examples/invoice-parser/README.md)
- [examples/invoice-parser/invoices/castlewater1.png](examples/invoice-parser/invoices/castlewater1.png)
- [examples/leap-slogan-example-ios/README.md](examples/leap-slogan-example-ios/README.md)

</details>



The iOS Slogan Generator is a reference application demonstrating how to integrate the LeapSDK into a native Apple ecosystem. It provides a complete end-to-end implementation of local AI inference, moving from bundle loading to real-time streaming generation within a standard mobile architecture.

## Purpose and Scope

This guide covers the technical implementation of an on-device creative slogan generator requiring no internet connection [examples/leap-slogan-example-ios/README.md:7-13](). It highlights the efficiency of small language models (SLMs) such as **LFM2-350M** on iOS hardware and details the three-layer architectural pattern separating SwiftUI views, observable view models, and the LeapSDK runtime [examples/leap-slogan-example-ios/README.md:26-43]().

### Technical Stack
*   **Language**: Swift 5.9+ [examples/leap-slogan-example-ios/README.md:76-76]()
*   **UI Framework**: SwiftUI [examples/leap-slogan-example-ios/README.md:85-86]()
*   **Inference Engine**: `LeapSDK` and `LeapSDKTypes` (distributed via Swift Package Manager) [examples/leap-slogan-example-ios/README.md:89-103]()
*   **State Management**: Swift Observation (`@Observable`) [examples/leap-slogan-example-ios/README.md:137-140]()

Sources: [examples/leap-slogan-example-ios/README.md:1-156]()

---

## Architecture and Data Flow

The application isolates concerns into three distinct layers. The architecture bridges natural language tasks to concrete code entities provided by the Swift SDK.

### System Architecture Diagram

```mermaid
graph TD
    subgraph "SwiftUI View Layer"
        ContentView["ContentView.swift"]
    end

    subgraph "ViewModel Layer"
        ViewModel["SloganViewModel"]
    end

    subgraph "LeapSDK Layer"
        Runner["ModelRunner"]
        Conv["Conversation"]
    end

    ContentView -- "Triggers generateSlogan()" --> ViewModel
    ViewModel -- "Initializes via Leap.load()" --> Runner
    ViewModel -- "Sends ChatMessage" --> Conv
    Conv -- "Streams Tokens" --> ViewModel
    ViewModel -- "Updates @Observable state" --> ContentView
```
Sources: [examples/leap-slogan-example-ios/README.md:28-43](), [examples/leap-slogan-example-ios/README.md:131-156]()

### Slogan Generation Sequence

The interaction flow handles asynchronous model responses, updating the UI per-token via delta events.

```mermaid
sequenceDiagram
    participant User as "User(UI)"
    participant VM as "SloganViewModel"
    participant SDK as "ModelRunner"
    
    User->>VM: "Input Business + Tap Generate"
    VM->>VM: "Set isGenerating = true"
    VM->>SDK: "conversation.chat(message)"
    loop Token Streaming
        SDK-->>VM: ".delta(token)"
        VM->>User: "Update generatedSlogan string"
    end
    SDK-->>VM: ".complete"
    VM->>VM: "Set isGenerating = false"
    VM->>User: "Enable UI Controls"
```
Sources: [examples/leap-slogan-example-ios/README.md:47-68](), [examples/leap-slogan-example-ios/README.md:220-227]()

Sources: [examples/leap-slogan-example-ios/README.md:28-68](), [examples/leap-slogan-example-ios/README.md:131-227]()

---

## Implementation Details

### 1. Model Loading
The SDK requires a packaged `.bundle` resource containing the model weights and runtime configurations [examples/leap-slogan-example-ios/README.md:107-108](). Loading occurs asynchronously to preserve main thread responsiveness.

*   **`Leap.load(url:)`**: An asynchronous factory method that instantiates the `ModelRunner` from a bundle file URL [examples/leap-slogan-example-ios/README.md:187-187]().
*   **`Conversation`**: Manages dialogue history and context windows, initialized directly with the active `ModelRunner` [examples/leap-slogan-example-ios/README.md:190-193]().

Sources: [examples/leap-slogan-example-ios/README.md:168-204]()

### 2. Streaming Generation
Token generation is driven through the `Conversation.chat()` asynchronous interface [examples/leap-slogan-example-ios/README.md:220-227]().

| Event Type | Action |
| :--- | :--- |
| `.delta(String)` | Appends incremental tokens to `generatedSlogan`, triggering a UI refresh [examples/leap-slogan-example-ios/README.md:58-63](). |
| `.complete` | Concludes generation and resets `isGenerating` state flags [examples/leap-slogan-example-ios/README.md:65-67](). |
| `.error` | Traps execution faults and populates `errorMessage` [examples/leap-slogan-example-ios/README.md:198-202](). |

Sources: [examples/leap-slogan-example-ios/README.md:47-68](), [examples/leap-slogan-example-ios/README.md:198-202]()

### 3. Dependency Management
The project integrates dependencies through Swift Package Manager (`https://github.com/Liquid4All/leap-ios.git`) [examples/leap-slogan-example-ios/README.md:93-97](). Runtime linking requires both package products:
1.  `LeapSDK`: Core model runner and execution engine [examples/leap-slogan-example-ios/README.md:100-100]().
2.  `LeapSDKTypes`: Shared type structures and definitions [examples/leap-slogan-example-ios/README.md:101-101]().

Sources: [examples/leap-slogan-example-ios/README.md:89-103]()

---

## Performance Considerations

*   **Model Selection**: While alternative variants are supported, **LFM2-350M** (~500MB) is recommended to optimize mobile footprint and token generation throughput [examples/leap-slogan-example-ios/README.md:110-111]().
*   **Hardware Acceleration**: On-device execution targets Apple Silicon Neural Engine and GPU acceleration. Simulator performance is non-representative of physical device speeds [examples/leap-slogan-example-ios/README.md:78-79]().
*   **MainActor Thread Safety**: State mutations inside `SloganViewModel` are bound to `@MainActor` to guarantee thread-safe UI updates during async stream iterations [examples/leap-slogan-example-ios/README.md:169-170](), [examples/leap-slogan-example-ios/README.md:221-222]().

Sources: [examples/leap-slogan-example-ios/README.md:72-111](), [examples/leap-slogan-example-ios/README.md:169-222]()

---

